"""Per-sample file names and the skill files of the baselines."""
from __future__ import annotations

from functools import cache
from importlib.resources import files

# Per-sample files. model.py and prompt.txt are what results/paper_baselines/ holds.
OUTPUT_PYTHON_FILENAME = "model.py"
OUTPUT_STL_FILENAME = "model.stl"
PROMPT_FILENAME = "prompt.txt"
TRACE_FILENAME = "trace.json"


def without_export(code: str) -> str:
    """The code as saved: the STL export line is only needed while generating,
    and ``cadtestbench evaluate`` ignores it."""
    lines = [line for line in code.splitlines() if "cq.exporters.export" not in line]
    return "\n".join(lines).rstrip() + "\n"


@cache
def read_skill(name: str) -> str:
    """Read a skill file shipped with the package (``cadquery_skills.md``, ``assert_skill.md``)."""
    return files("baselines").joinpath("skills", name).read_text(encoding="utf-8")
