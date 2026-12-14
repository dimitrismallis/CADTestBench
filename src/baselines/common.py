"""Shared pieces: the result of one generation, per-sample file names, skill files."""
from __future__ import annotations

from dataclasses import dataclass, field
from functools import cache
from importlib.resources import files
from typing import Any

# Per-sample files. gpt_generated.py and prompt.txt are what results/paper_baselines/ holds.
OUTPUT_PYTHON_FILENAME = "gpt_generated.py"
OUTPUT_STL_FILENAME = "gpt_generated.stl"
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


@cache
def read_skill(name: str) -> str:
    """Read a skill file shipped with the package (``cadquery_skills.md``, ``assert_skill.md``)."""
    return files("baselines").joinpath("skills", name).read_text(encoding="utf-8")
