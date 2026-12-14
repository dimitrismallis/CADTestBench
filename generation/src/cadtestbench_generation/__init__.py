"""Regenerate the code-generating baselines of the CADTestBench paper.

One file per method in :mod:`cadtestbench_generation.methods`; the single-shot
and ReAct loops they share are in ``single_shot.py`` and ``react_loop.py``.
"""
from .methods import METHODS
from .paper_runs import PAPER_RUNS, PLANNERS, resolve_settings
from .runner import run_generation

__all__ = ["METHODS", "PAPER_RUNS", "PLANNERS", "resolve_settings", "run_generation"]
