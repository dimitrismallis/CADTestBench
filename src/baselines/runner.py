"""Run a method over the CADTestBench prompts of one split.

Writes the layout that ``cadtestbench evaluate`` reads::

    <out>/config.json
    <out>/generation_summary.json
    <out>/generated_models/<sample_id>/model.py           # the model's code
    <out>/generated_models/<sample_id>/prompt.txt
    <out>/generated_models/<sample_id>/generation.json    # outcome, time, tokens
    <out>/generated_models/<sample_id>/trace.json         # raw replies, per-call usage
    <out>/generated_models/<sample_id>/react_attempt_*.py (ReAct methods)

The sample loop (workers, resume, summary) is
:func:`cadtestbench.generation.runner.run_samples`.
"""
from __future__ import annotations

import re
import shutil
import threading
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from cadtestbench.data_source import HFDatasetSource
from cadtestbench.generation.runner import run_samples

from .common import OUTPUT_PYTHON_FILENAME

_ATTEMPT_RE = re.compile(r"react_attempt_(\d+)\.py$")


def run_generation(
    gen: Any,
    partition: str,
    out_dir: Path,
    dataset: str,
    sample_ids: Iterable[str] | None = None,
    limit: int | None = None,
    workers: int = 1,
    retry_failed: bool = False,
    stop: threading.Event | None = None,
) -> dict[str, Any]:
    """Run method ``gen`` (one of :data:`METHODS`, built) on every prompt of
    ``partition`` and write the results into ``out_dir``.

    Setting ``stop`` ends the run as Ctrl-C does.
    """
    source = HFDatasetSource(dataset, partition)
    ids: list[str] = list(sample_ids) if sample_ids else source.sample_ids()
    unknown = [sid for sid in ids if sid not in source]
    if unknown:
        raise ValueError(f"Sample ids not in the {partition} split: {unknown}")
    if limit is not None:
        ids = ids[:limit]
    return run_samples(
        gen,
        {sid: source.prompt_for(sid) for sid in ids},
        out_dir,
        settings={**gen.describe(), "partition": partition},
        extra_config={"dataset": dataset},
        label=f"{gen.name} / {gen.model} on {partition}",
        workers=workers,
        retry_failed=retry_failed,
        stop=stop,
        on_error=_discard_code,
        on_failure=_use_last_attempt,
    )


def _discard_code(sample_dir: Path) -> None:
    """Code from a trajectory cut short by an API error must not be scored as the model's answer."""
    (sample_dir / OUTPUT_PYTHON_FILENAME).unlink(missing_ok=True)


def _use_last_attempt(sample_dir: Path) -> dict[str, Any]:
    """If a ReAct run never succeeded, keep its last attempt as model.py.

    The released results/paper_baselines/ folder does the same, so a failed sample is scored
    on the model's last code instead of counting as missing.
    """
    if (sample_dir / OUTPUT_PYTHON_FILENAME).exists():
        return {}
    attempts = []
    for p in sample_dir.glob("react_attempt_*.py"):
        m = _ATTEMPT_RE.search(p.name)
        if m:
            attempts.append((int(m.group(1)), p))
    if not attempts:
        return {}
    last = max(attempts)[1]
    shutil.copy2(last, sample_dir / OUTPUT_PYTHON_FILENAME)
    return {"model_from": last.name}
