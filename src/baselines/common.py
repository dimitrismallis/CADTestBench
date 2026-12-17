"""Shared pieces: the result of one generation, per-sample file names, skill files."""
from __future__ import annotations

from dataclasses import dataclass, field
from functools import cache
from importlib.resources import files
from typing import Any

# Per-sample files. model.py and prompt.txt are what results/paper_baselines/ holds.
OUTPUT_PYTHON_FILENAME = "model.py"
OUTPUT_STL_FILENAME = "model.stl"
PROMPT_FILENAME = "prompt.txt"
TRACE_FILENAME = "trace.json"


@dataclass
class GenerationResult:
    """Outcome of one sample. ``success`` means the final code ran and wrote an STL."""

    success: bool
    error: str | None = None
    generation_time: float = 0.0
    metadata: dict[str, Any] = field(default_factory=dict)


class Interrupted(Exception):
    """The run was stopped (Ctrl-C) while this sample was in progress."""


def without_export(code: str) -> str:
    """The code as saved: the STL export line is only needed while generating,
    and ``cadtestbench evaluate`` ignores it."""
    lines = [line for line in code.splitlines() if "cq.exporters.export" not in line]
    return "\n".join(lines).rstrip() + "\n"


@cache
def read_skill(name: str) -> str:
    """Read a skill file shipped with the package (``cadquery_skills.md``, ``assert_skill.md``)."""
    return files("baselines").joinpath("skills", name).read_text(encoding="utf-8")
