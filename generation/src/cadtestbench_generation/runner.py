"""Run a method over the CADTestBench prompts of one split.

Writes the layout that ``cadtestbench evaluate`` reads::

    <out>/config.json
    <out>/generation_summary.json
    <out>/generated_models/<sample_id>/gpt_generated.py   # the model's code
    <out>/generated_models/<sample_id>/prompt.txt
    <out>/generated_models/<sample_id>/generation.json    # outcome, time, tokens
    <out>/generated_models/<sample_id>/trace.json         # raw replies, per-call usage
    <out>/generated_models/<sample_id>/react_attempt_*.py (ReAct methods)

Each sample ends as ``success``, ``failed`` (the model's code did not work) or
``error`` (the API call failed). Running the same command again redoes the
``error`` samples and those never finished; ``retry_failed`` also redoes
``failed`` ones.
"""
from __future__ import annotations

import json
import platform
import re
import shutil
import threading
import time
from collections.abc import Iterable
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from cadtestbench.constants import generated_models_dir
from cadtestbench.data_source import HFDatasetSource

from .common import OUTPUT_PYTHON_FILENAME, Interrupted
from .llm import APIError, FatalAPIError
from .methods import METHODS

STATUS_FILENAME = "generation.json"
_ATTEMPT_RE = re.compile(r"react_attempt_(\d+)\.py$")


def build_generator(settings: dict[str, Any], api_key: str | None = None):
    cls = METHODS[settings["method"]]
    kwargs = {k: settings[k] for k in ("temperature", "timeout", "max_tokens", "max_iterations") if k in settings}
    return cls(provider=settings["provider"], model=settings["model"], api_key=api_key, **kwargs)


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
    stop: threading.Event | None = None,
) -> dict[str, Any]:
    """Generate code for each prompt of ``settings["partition"]`` into ``out_dir``.

    ``generator`` replaces the one built from ``settings`` (tests). Setting
    ``stop`` ends the run as Ctrl-C does.
    """
    out_dir = Path(out_dir)
    models_dir = out_dir / generated_models_dir
    models_dir.mkdir(parents=True, exist_ok=True)
    stop = stop or threading.Event()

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

    def one(sid: str) -> dict[str, Any] | None:
        if stop.is_set():
            return None
        sample_dir = models_dir / sid
        # Start clean, so no file of an earlier, unfinished run is taken for this one's.
        if sample_dir.exists():
            shutil.rmtree(sample_dir)
        try:
            result = gen.generate(source.prompt_for(sid), sample_dir, stop=stop)
        except Interrupted:
            return None  # not recorded: redone on the next run
        except FatalAPIError:
            stop.set()
            raise
        except Exception as e:  # API failure (or a bug), not the model's doing: redone on the next run
            # Code from a trajectory cut short must not be scored as the model's answer.
            (sample_dir / OUTPUT_PYTHON_FILENAME).unlink(missing_ok=True)
            error = str(e) if isinstance(e, APIError) else f"{type(e).__name__}: {e}"
            return _write_status(sample_dir, {"sample_id": sid, "outcome": "error", "success": False, "error": error})

        meta = dict(result.metadata)
        calls = meta.pop("llm_calls", [])
        status = {
            "sample_id": sid,
            "outcome": "success" if result.success else "failed",
            "success": result.success,
            "error": result.error,
            "generation_time": round(result.generation_time, 2),
            **meta,
            **_usage(calls),
        }
        if not result.success:
            fallback = _use_last_attempt(sample_dir)
            if fallback:
                status["gpt_generated_from"] = fallback
        return _write_status(sample_dir, status)

    start = time.time()
    done = 0
    pool = ThreadPoolExecutor(max_workers=max(1, workers))
    futures = [pool.submit(one, sid) for sid in todo]
    try:
        for fut in as_completed(futures):
            status = fut.result()
            if status is None:
                continue
            done += 1
            mark = {"success": "ok   ", "failed": "FAIL ", "error": "ERROR"}[status["outcome"]]
            print(f"  [{done}/{len(todo)}] {mark} {status['sample_id']}")
    except BaseException as e:  # Ctrl-C, or a rejected key
        stop.set()
        pool.shutdown(wait=False, cancel_futures=True)
        if isinstance(e, KeyboardInterrupt):
            print(
                "\nStopping. Samples in progress stop after their current step and are "
                "not recorded; run the same command again to continue."
            )
        raise
    pool.shutdown()
    if stop.is_set():
        raise Interrupted("The run was stopped; run the same command again to continue.")

    summary = _summarize(models_dir, ids)
    summary["elapsed_seconds"] = round(time.time() - start, 1)
    summary["skipped_existing"] = skipped
    (out_dir / "generation_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(
        f"Done: {summary['successful']} succeeded, {summary['failed']} failed, "
        f"{summary['errors']} API errors, {summary['missing']} missing, out of "
        f"{summary['samples']}. Saved to {out_dir}"
    )
    if summary["errors"] or summary["missing"]:
        print("Run the same command again to redo the API errors and missing samples.")
    return summary


def _write_status(sample_dir: Path, status: dict[str, Any]) -> dict[str, Any]:
    sample_dir.mkdir(parents=True, exist_ok=True)
    (sample_dir / STATUS_FILENAME).write_text(json.dumps(status, indent=2), encoding="utf-8")
    return status


def _usage(calls: list[dict[str, Any]]) -> dict[str, Any]:
    """Totals over a sample's LLM calls; per-call details are in trace.json."""
    return {
        "llm_calls": len(calls),
        "input_tokens": sum(c.get("input_tokens") or 0 for c in calls),
        "output_tokens": sum(c.get("output_tokens") or 0 for c in calls),
        "replies_cut_by_token_limit": sum(bool(c.get("hit_token_limit")) for c in calls),
        "models_reported": sorted({c["model"] for c in calls if c.get("model")}),
    }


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


def _outcome(sample_dir: Path) -> str | None:
    try:
        return json.loads((sample_dir / STATUS_FILENAME).read_text()).get("outcome")
    except Exception:
        return None


def _should_skip(sample_dir: Path, retry_failed: bool) -> bool:
    outcome = _outcome(sample_dir)
    return outcome == "success" or (outcome == "failed" and not retry_failed)


def _summarize(models_dir: Path, ids: list[str]) -> dict[str, Any]:
    counts = {"success": 0, "failed": 0, "error": 0, None: 0}
    totals = {"llm_calls": 0, "input_tokens": 0, "output_tokens": 0, "replies_cut_by_token_limit": 0}
    models: set[str] = set()
    for sid in ids:
        try:
            status = json.loads((models_dir / sid / STATUS_FILENAME).read_text())
        except Exception:
            status = {}
        counts[status.get("outcome") if status.get("outcome") in counts else None] += 1
        for k in totals:
            totals[k] += status.get(k) or 0
        models.update(status.get("models_reported", []))
    return {
        "samples": len(ids),
        "successful": counts["success"],
        "failed": counts["failed"],
        "errors": counts["error"],
        "missing": counts[None],
        **totals,
        "models_reported": sorted(models),
    }


def _package_versions() -> dict[str, str]:
    from importlib.metadata import PackageNotFoundError, version

    out = {}
    for name in (
        "cadtestbench", "cadtestbench-generation", "cadquery", "cadquery-ocp", "langchain-core",
        "langchain-openai", "langchain-anthropic", "langchain-nebius",
    ):
        try:
            out[name] = version(name)
        except PackageNotFoundError:
            pass
    return out
