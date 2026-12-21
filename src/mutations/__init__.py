"""Write requirement-breaking mutations of reference CadQuery programs (``cadtestbench generate_mutations``).

Stage 1 of building CADTests: a test must pass on the reference and fail on its
mutations. ``generator.py`` holds the paper's prompts and procedure; the inputs
are read by :mod:`cadtestbench.generation.sources`.
"""
from .generator import MutationGenerator

__all__ = ["MutationGenerator"]
