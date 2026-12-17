"""Run a generator over many samples and record each outcome.

A generator has ``generate(input, sample_dir, stop=None) -> GenerationResult``
and ``describe() -> dict``. :func:`run_samples` writes::

    <out>/config.json                                  # settings, versions
    <out>/generation_summary.json                      # counts, tokens
    <out>/generated_models/<sample_id>/generation.json # outcome, time, tokens
    <out>/generated_models/<sample_id>/...             # whatever the generator writes

Each sample ends as ``success``, ``failed`` (the model's output did not work) or
``error`` (the API call failed). Running the same command again redoes the
``error`` samples and those never finished; ``retry_failed`` also redoes
``failed`` ones.
"""
from __future__ import annotations

import json
import platform
import shutil
import threading
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from ..constants import generated_models_dir
from .llm import APIError, FatalAPIError

STATUS_FILENAME = "generation.json"


@dataclass
class GenerationResult:
    """Outcome of one sample, as the generator judges it."""

    success: bool
    error: str | None = None
    generation_time: float = 0.0
    # Recorded in generation.json; "llm_calls" (a list of llm.call_info dicts) is summed into token counts.
    metadata: dict[str, Any] = field(default_factory=dict)


class Interrupted(Exception):
    """The run was stopped (Ctrl-C) while this sample was in progress."""


def run_samples(
    gen: Any,
    inputs: dict[str, Any],
    out_dir: Path,
    settings: dict[str, Any],
    extra_config: dict[str, Any] | None = None,
    label: str = "",
    workers: int = 1,
    retry_failed: bool = False,
    stop: threading.Event | None = None,
    on_error: Callable[[Path], None] | None = None,
    on_failure: Callable[[Path], dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Call ``gen.generate(inputs[sid], sample_dir, stop=stop)`` for every sample
    id, in ``workers`` threads, and record each outcome under ``out_dir``.

    ``on_error(sample_dir)`` runs after an API error, to discard partial output;
    ``on_failure(sample_dir)`` runs after a failed sample and returns extra
    fields for its generation.json. Setting ``stop`` ends the run as Ctrl-C does.
    """
    out_dir = Path(out_dir)
    models_dir = out_dir / generated_models_dir
    models_dir.mkdir(parents=True, exist_ok=True)
    stop = stop or threading.Event()
    ids = list(inputs)

    config = {
        "settings": settings,
        **(extra_config or {}),
        "created": datetime.now(UTC).isoformat(timespec="seconds"),
        "python": platform.python_version(),
        "packages": _package_versions(),
    }
    (out_dir / "config.json").write_text(json.dumps(config, indent=2), encoding="utf-8")

    todo = [sid for sid in ids if not _should_skip(models_dir / sid, retry_failed)]
    skipped = len(ids) - len(todo)
    print(f"{label}: {len(todo)} to generate, {skipped} already done")

    def one(sid: str) -> dict[str, Any] | None:
        if stop.is_set():
            return None
        sample_dir = models_dir / sid
        # Start clean, so no file of an earlier, unfinished run is taken for this one's.
        if sample_dir.exists():
            shutil.rmtree(sample_dir)
        try:
            result = gen.generate(inputs[sid], sample_dir, stop=stop)
        except Interrupted:
            return None  # not recorded: redone on the next run
        except FatalAPIError:
            stop.set()
            raise
        except Exception as e:  # API failure (or a bug), not the model's doing: redone on the next run
            if on_error:
                on_error(sample_dir)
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
        if not result.success and on_failure:
            status.update(on_failure(sample_dir))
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
    """Totals over a sample's LLM calls."""
    return {
        "llm_calls": len(calls),
        "input_tokens": sum(c.get("input_tokens") or 0 for c in calls),
        "output_tokens": sum(c.get("output_tokens") or 0 for c in calls),
        "replies_cut_by_token_limit": sum(bool(c.get("hit_token_limit")) for c in calls),
        "models_reported": sorted({c["model"] for c in calls if c.get("model")}),
    }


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
        "cadtestbench", "cadquery", "cadquery-ocp", "langchain-core",
        "langchain-openai", "langchain-anthropic", "langchain-nebius",
    ):
        try:
            out[name] = version(name)
        except PackageNotFoundError:
            pass
    return out
