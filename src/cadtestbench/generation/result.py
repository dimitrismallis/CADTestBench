"""Shared result type, output file names and skill-file access."""
from __future__ import annotations

from dataclasses import dataclass, field
from importlib.resources import files
from typing import Any

# Per-sample files, as in the released baselines/ folder.
OUTPUT_PYTHON_FILENAME = "gpt_generated.py"
OUTPUT_STL_FILENAME = "gpt_generated.stl"
PROMPT_FILENAME = "prompt.txt"
TRACE_FILENAME = "react_trace.json"


@dataclass
class GenerationResult:
    success: bool
    error: str | None = None
    generation_time: float = 0.0
    metadata: dict[str, Any] = field(default_factory=dict)


def read_skill(name: str) -> str:
    """Read a skill file shipped with the package (``cadquery_skills.md``, ``assert_skill.md``)."""
    return files("cadtestbench.generation").joinpath("skills", name).read_text(encoding="utf-8")
