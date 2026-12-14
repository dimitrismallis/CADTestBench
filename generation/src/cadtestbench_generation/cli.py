"""`cadtestbench-generate`: regenerate one of the paper's code-generating baselines."""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from .common import Interrupted
from .llm import API_KEY_ENV, PROVIDERS, FatalAPIError
from .methods import METHODS
from .paper_runs import PAPER_RUNS, PLANNERS, resolve_settings

DEFAULT_DATASET = "dimitrismallis/CADTestBench"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cadtestbench-generate",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description=(
            "Generate CadQuery code for every prompt of a split with one of the paper's\n"
            "code-generating baselines, then score it with `cadtestbench evaluate`."
        ),
        epilog=f"""
Methods : {", ".join(METHODS)}
Planners: GPT-5.2, Claude-4.6-Sonnet (all methods); DeepSeek-V3, Qwen3-Coder-480B (React).
          Any other planner name works with --provider and --model.

Examples:
  cadtestbench-generate React GPT-5.2 --partition abstract --limit 3
  cadtestbench evaluate runs/React/GPT-5.2/Abstract --partition abstract
  cadtestbench-generate Skilled my-model --provider openai --model gpt-4.1 --partition detailed
  cadtestbench-generate --list
        """,
    )
    parser.add_argument("method", nargs="?", help="Baseline method, e.g. React")
    parser.add_argument("planner", nargs="?", help="Planner (LLM), e.g. GPT-5.2")
    parser.add_argument(
        "--partition", choices=("abstract", "detailed"), help="Prompt split to generate for (required)."
    )
    parser.add_argument(
        "--out", type=Path, help="Output run folder. Default: runs/<method>/<planner>/<Abstract|Detailed>."
    )
    parser.add_argument(
        "--dataset", default=DEFAULT_DATASET,
        help=f"Hub id or local Parquet root to read the prompts from. Default: {DEFAULT_DATASET}.",
    )
    parser.add_argument("--limit", type=int, help="Generate only the first N samples.")
    parser.add_argument("--sample-ids", nargs="+", help="Specific sample IDs to generate.")
    parser.add_argument("--workers", type=int, default=1, help="Samples generated in parallel. Default: 1.")
    parser.add_argument(
        "--retry-failed", action="store_true",
        help="Also redo samples whose code failed in an earlier run into the same folder.",
    )
    parser.add_argument("--provider", choices=PROVIDERS, help="Override the provider.")
    parser.add_argument("--model", help="Override the model name.")
    parser.add_argument(
        "--max-tokens", type=int,
        help="Override the reply length limit (1024 reproduces Claude's single-shot paper runs).",
    )
    parser.add_argument("--list", action="store_true", help="List the paper runs and their settings.")
    return parser


def _dataset_source(raw: str) -> str:
    """Local folders are made absolute; Hub ids pass through."""
    p = Path(raw).expanduser()
    return str(p.resolve()) if p.is_dir() else raw


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.list:
        for (method, planner), cfg in PAPER_RUNS.items():
            print(f"{method:13s} {planner:18s} {PLANNERS[planner]['model']:38s} {cfg}")
        return 0

    if not args.method or not args.planner or not args.partition:
        print("Error: METHOD, PLANNER and --partition are required (see --help).", file=sys.stderr)
        print(f"       Methods: {', '.join(METHODS)}", file=sys.stderr)
        return 1

    try:
        settings = resolve_settings(
            args.method, args.planner, args.partition,
            provider=args.provider, model=args.model, max_tokens=args.max_tokens,
        )
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    key_env = API_KEY_ENV[settings["provider"]]
    if not os.environ.get(key_env):
        print(f"Error: set {key_env} to run {settings['model']}.", file=sys.stderr)
        return 1

    from .runner import run_generation

    out = args.out or Path("runs") / settings["method"] / settings["planner"] / args.partition.capitalize()
    try:
        run_generation(
            settings,
            out_dir=out,
            dataset=_dataset_source(args.dataset),
            sample_ids=args.sample_ids,
            limit=args.limit,
            workers=args.workers,
            retry_failed=args.retry_failed,
        )
    except (KeyboardInterrupt, Interrupted):
        return 130
    except FatalAPIError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    print(f"Score it with: cadtestbench evaluate {out} --partition {args.partition}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
