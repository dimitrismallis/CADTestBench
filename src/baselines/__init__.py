"""Regenerate the code-generating baselines of the CADTestBench paper.

One file per method in :mod:`baselines.methods`; the single-shot and ReAct
loops they share are in ``single_shot.py`` and ``react_loop.py``.
"""
from .methods import METHODS
from .runner import run_generation

__all__ = ["METHODS", "run_generation"]
