#!/usr/bin/env python3
"""Evaluate every baseline in results/paper_baselines/ and print the results table.

Runs ``cadtestbench evaluate`` on the Detailed and Abstract split of each
baseline, with the command's default settings, and prints IR / RS / PR in the
layout of the README's "Expected results" table. Each run is saved under the
evaluation root like any other ``cadtestbench evaluate`` run.

Examples, from the project root after ``pip install -e .``:

    python scripts/run_all_baselines.py
    python scripts/run_all_baselines.py --jobs 2 --dataset data/hf
    python scripts/run_all_baselines.py --revision v1.0   # the paper's table, on dataset v1.0
    python scripts/run_all_baselines.py --limit 5     # quick check, 5 samples per run
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

BASELINES_ROOT = Path(__file__).resolve().parents[1] / "results" / "paper_baselines"

SPLITS = ("Detailed", "Abstract")

# (section, [(method, planner, folder under results/paper_baselines/)]), in README order.
SECTIONS = [
    ("Train-free baselines", [
        ("CadCodeVerify", "GPT-4.1", "CADCodeVerify"),
        ("5-shots", "GPT-5.2", "5-shots/GPT-5.2"),
        ("Skilled", "GPT-5.2", "Skilled/GPT-5.2"),
        ("ReAct", "DeepSeek-V3", "React/DeepSeek-V3"),
        ("ReAct", "Qwen3-Coder-480B", "React/Qwen3-Coder-480B"),
        ("ReAct", "GPT-5.2", "React/GPT-5.2"),
        ("ReAct + Image", "GPT-5.2", "React_Image/GPT-5.2"),
        ("5-shots", "Claude-4.6-Sonnet", "5-shots/Claude-4.6-Sonnet"),
        ("Skilled", "Claude-4.6-Sonnet", "Skilled/Claude-4.6-Sonnet"),
        ("ReAct", "Claude-4.6-Sonnet", "React/Claude-4.6-Sonnet"),
    ]),
    ("Test-based baselines (ours)", [
        ("CADTests", "GPT-5.2", "CADTests/GPT-5.2"),
        ("CADTests + Log", "GPT-5.2", "CADTests_Log/GPT-5.2"),
        ("CADTests", "Claude-4.6-Sonnet", "CADTests/Claude-4.6-Sonnet"),
        ("CADTests + Log", "Claude-4.6-Sonnet", "CADTests_Log/Claude-4.6-Sonnet"),
    ]),
]


def run_one(folder: str, split: str, args: argparse.Namespace):
    """Evaluate one split of one baseline; return ((IR, RS, PR), output dir)."""
    cmd = [
        sys.executable, "-m", "cadtestbench", "evaluate",
        str(BASELINES_ROOT / folder / split),
        "--partition", split.lower(),
        "--run-label", folder.replace("/", "_"),
    ]
    if args.dataset:
        cmd += ["--dataset", args.dataset]
    if args.revision:
        cmd += ["--revision", args.revision]
    if args.eval_root:
        cmd += ["--eval-root", args.eval_root]
    if args.limit:
        cmd += ["--limit", str(args.limit)]

    proc = subprocess.run(cmd, capture_output=True, text=True)
    saved = [ln.split(":", 1)[1].strip() for ln in proc.stdout.splitlines()
             if ln.strip().startswith("Saved to")]
    if proc.returncode != 0 or not saved:
        tail = "\n".join((proc.stdout + proc.stderr).strip().splitlines()[-15:])
        raise RuntimeError(f"`{' '.join(cmd)}` failed:\n{tail}")

    out_dir = Path(saved[-1])
    summary = json.loads((out_dir / "evaluation_summary.json").read_text())
    agg = summary["aggregate_metrics"]["cadtest"]
    scores = (agg["invalid_sample_percentage"] / 100, agg["rs"] / 100, agg["pr"] / 100)
    return scores, out_dir


def print_table(results) -> None:
    w_method = max(len(m) for _, rows in SECTIONS for m, _, _ in rows)
    w_planner = max(len(p) for _, rows in SECTIONS for _, p, _ in rows)
    head = f"{'Method':<{w_method}}  {'Planner':<{w_planner}}"
    metrics = " ".join(f"{name:>6}" for name in ("IR ↓", "RS ↑", "PR ↑"))
    print()
    print(f"{'':<{len(head)}}  {'Detailed':^20}   {'Abstract':^20}")
    print(f"{head}  {metrics}   {metrics}")
    print("-" * (len(head) + 45))
    for section, rows in SECTIONS:
        print(section)
        for method, planner, folder in rows:
            parts = []
            for split in SPLITS:
                scores = results.get((folder, split))
                parts.append(" ".join(f"{x:>6.3f}" for x in scores) if scores
                             else f"{'failed':>20}")
            print(f"{method:<{w_method}}  {planner:<{w_planner}}  {parts[0]}   {parts[1]}")
    print()


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dataset", help="Passed to `cadtestbench evaluate` "
                        "(local Parquet root or Hugging Face repo id).")
    parser.add_argument("--revision", help="Passed to `cadtestbench evaluate`: the version of "
                        "the Hugging Face dataset, e.g. v1.0. Default: the latest version.")
    parser.add_argument("--eval-root", help="Passed to `cadtestbench evaluate`; "
                        "where the evaluation runs are saved.")
    parser.add_argument("--limit", type=int, help="Evaluate only the first N samples of each split.")
    parser.add_argument("--jobs", type=int, default=min(4, os.cpu_count() or 1),
                        help="Evaluations to run at the same time (default: %(default)s). "
                        "Each one needs about 0.5 GB of memory.")
    args = parser.parse_args()

    jobs = [(folder, split) for _, rows in SECTIONS for _, _, folder in rows for split in SPLITS]
    missing = [f"{f}/{s}" for f, s in jobs if not (BASELINES_ROOT / f / s / "generated_models").is_dir()]
    if missing:
        print("Missing baseline folders under results/paper_baselines/: " + ", ".join(missing), file=sys.stderr)
        return 1

    print(f"Evaluating {len(jobs)} baseline splits, {args.jobs} at a time …", flush=True)
    results, failures = {}, []
    start = time.time()
    with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        futures = {pool.submit(run_one, folder, split, args): (folder, split)
                   for folder, split in jobs}
        for done, future in enumerate(as_completed(futures), 1):
            folder, split = futures[future]
            try:
                scores, out_dir = future.result()
            except Exception as e:  # report every failed run, then exit non-zero
                failures.append(f"{folder}/{split}: {e}")
                print(f"[{done:>2}/{len(jobs)}] {folder}/{split}  FAILED", flush=True)
                continue
            results[(folder, split)] = scores
            ir, rs, pr = scores
            print(f"[{done:>2}/{len(jobs)}] {folder}/{split}  "
                  f"IR {ir:.3f}  RS {rs:.3f}  PR {pr:.3f}  → {out_dir}", flush=True)

    print_table(results)
    print(f"Done in {(time.time() - start) / 60:.1f} min.")
    for failure in failures:
        print(f"\n{failure}", file=sys.stderr)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
