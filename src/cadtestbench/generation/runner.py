"""Run a generation baseline over the CADTestBench prompts.

Writes the layout that ``cadtestbench evaluate`` reads::

    <out>/config.json
    <out>/generation_summary.json
    <out>/generated_models/<sample_id>/gpt_generated.py   # the model's code
    <out>/generated_models/<sample_id>/prompt.txt
    <out>/generated_models/<sample_id>/generation.json    # success, error, time
    <out>/generated_models/<sample_id>/react_attempt_*.py, react_trace.json   (ReAct methods)
"""
from __future__ import annotations

import json
import platform
import re
import shutil
import time
from collections.abc import Iterable
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from ..constants import generated_models_dir
from ..data_source import HFDatasetSource
from .react import REACT_VARIANTS, ReactGenerator
from .result import OUTPUT_PYTHON_FILENAME, GenerationResult
from .single_shot import SINGLE_SHOT_VARIANTS, SingleShotGenerator

STATUS_FILENAME = "generation.json"
_ATTEMPT_RE = re.compile(r"react_attempt_(\d+)\.py$")


def build_generator(settings: dict[str, Any], api_key: str | None = None):
    method = settings["method"]
    common = {
        "provider": settings["provider"],
        "model": settings["model"],
        "api_key": api_key,
        "temperature": settings.get("temperature", 0),
        "timeout": settings.get("timeout", 60),
    }
    if method in SINGLE_SHOT_VARIANTS:
        return SingleShotGenerator(method, **common)
    if method in REACT_VARIANTS:
        return ReactGenerator(
            method,
            max_tokens=settings.get("max_tokens"),
            max_iterations=settings.get("max_iterations", 4),
            **common,
        )
    raise ValueError(f"Unknown method {method!r}")


def _use_last_attempt(sample_dir: Path) -> str | None:
    """If a ReAct run never succeeded, keep its last attempt as gpt_generated.py.

    The released baselines/ folder does the same, so a failed sample is scored
    on the model's last code instead of counting as missing.
    """
    if (sample_dir / OUTPUT_PYTHON_FILENAME).exists():
        return None
    attempts = []
    for p in sample_dir.glob("react_attempt_*.py"):
        m = _ATTEMPT_RE.search(p.name)
        if m:
            attempts.append((int(m.group(1)), p))
    if not attempts:
        return None
    last = max(attempts)[1]
    shutil.copy2(last, sample_dir / OUTPUT_PYTHON_FILENAME)
    return last.name


def _should_skip(sample_dir: Path, retry_failed: bool) -> bool:
    status_file = sample_dir / STATUS_FILENAME
    if not status_file.exists():
        return False
    try:
        status = json.loads(status_file.read_text())
    except Exception:
        return False
    return bool(status.get("success")) or not retry_failed


def run_generation(
    settings: dict[str, Any],
    out_dir: Path,
    dataset: str,
    sample_ids: Iterable[str] | None = None,
    limit: int | None = None,
    workers: int = 1,
    retry_failed: bool = False,
    api_key: str | None = None,
    generator: Any = None,
) -> dict[str, Any]:
    """Generate code for each prompt of ``settings["partition"]`` into ``out_dir``.

    Samples that already have a ``generation.json`` are skipped (resume); with
    ``retry_failed`` the failed ones are run again. ``generator`` can be passed
    to use a pre-built generator (tests).
    """
    out_dir = Path(out_dir)
    models_dir = out_dir / generated_models_dir
    models_dir.mkdir(parents=True, exist_ok=True)

    source = HFDatasetSource(dataset, settings["partition"])
    ids: list[str] = list(sample_ids) if sample_ids else source.sample_ids()
    unknown = [sid for sid in ids if sid not in source]
    if unknown:
        raise ValueError(f"Sample ids not in the {settings['partition']} split: {unknown}")
    if limit is not None:
        ids = ids[:limit]

    gen = generator or build_generator(settings, api_key=api_key)

    config = {
        "settings": settings,
        "dataset": dataset,
        "created": datetime.now(UTC).isoformat(timespec="seconds"),
        "python": platform.python_version(),
        "packages": _package_versions(),
    }
    (out_dir / "config.json").write_text(json.dumps(config, indent=2), encoding="utf-8")

    todo = [sid for sid in ids if not _should_skip(models_dir / sid, retry_failed)]
    skipped = len(ids) - len(todo)
    print(
        f"{settings['method']} / {settings['planner']} ({settings['model']}) on "
        f"{settings['partition']}: {len(todo)} to generate, {skipped} already done"
    )

    def one(sid: str) -> dict[str, Any]:
        sample_dir = models_dir / sid
        # A retried or interrupted sample starts clean, so no file from the
        # earlier run (e.g. an old react_attempt) is taken for this run's.
        if sample_dir.exists():
            shutil.rmtree(sample_dir)
        try:
            result = gen.generate(source.prompt_for(sid), sample_dir)
        except Exception as e:  # keep going on unexpected errors
            result = GenerationResult(success=False, error=f"{type(e).__name__}: {e}")
        status = {
            "sample_id": sid,
            "success": result.success,
            "error": result.error,
            "generation_time": round(result.generation_time, 2),
            **{k: v for k, v in result.metadata.items() if k != "execution_output"},
        }
        fallback = _use_last_attempt(sample_dir)
        if fallback:
            status["gpt_generated_from"] = fallback
        (sample_dir / STATUS_FILENAME).write_text(json.dumps(status, indent=2), encoding="utf-8")
        return status

    start = time.time()
    done = 0
    statuses: list[dict[str, Any]] = []
    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        futures = {pool.submit(one, sid): sid for sid in todo}
        for fut in as_completed(futures):
            status = fut.result()
            statuses.append(status)
            done += 1
            mark = "ok  " if status["success"] else "FAIL"
            print(f"  [{done}/{len(todo)}] {mark} {status['sample_id']}")

    summary = _summarize(models_dir, ids)
    summary["elapsed_seconds"] = round(time.time() - start, 1)
    summary["skipped_existing"] = skipped
    (out_dir / "generation_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(
        f"Done: {summary['successful']} succeeded, {summary['failed']} failed, "
        f"{summary['missing']} missing, out of {summary['samples']}. Saved to {out_dir}"
    )
    return summary


def _summarize(models_dir: Path, ids: list[str]) -> dict[str, Any]:
    ok = failed = missing = 0
    for sid in ids:
        f = models_dir / sid / STATUS_FILENAME
        if not f.exists():
            missing += 1
            continue
        try:
            success = bool(json.loads(f.read_text()).get("success"))
        except Exception:
            success = False
        ok += success
        failed += not success
    return {"samples": len(ids), "successful": ok, "failed": failed, "missing": missing}


def _package_versions() -> dict[str, str]:
    from importlib.metadata import PackageNotFoundError, version

    out = {}
    for name in (
        "cadtestbench", "cadquery", "cadquery-ocp", "langchain-core",
        "langchain-openai", "langchain-anthropic", "langchain-nebius",
    ):
        try:
            out[name] = version(name)
        except PackageNotFoundError:
            pass
    return out
