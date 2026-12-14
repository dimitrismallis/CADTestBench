"""Regenerate the paper's code-generating baselines.

Needs the ``generation`` extra: ``pip install -e '.[generation]'``.
"""
from .paper_configs import METHODS, PAPER_RUNS, PLANNERS, resolve_settings
from .react import ReactGenerator
from .runner import run_generation
from .single_shot import SingleShotGenerator

__all__ = [
    "METHODS",
    "PAPER_RUNS",
    "PLANNERS",
    "ReactGenerator",
    "SingleShotGenerator",
    "resolve_settings",
    "run_generation",
]
