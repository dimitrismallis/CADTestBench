"""Write requirement-breaking mutations of reference CadQuery programs (``cadtestbench mutate``).

Stage 1 of building CADTests: a test must pass on the reference and fail on its
mutations. ``generator.py`` holds the paper's prompts and procedure;
``sources.py`` reads the inputs (CADPrompt or your own JSONL).
"""
from .generator import MutationGenerator
from .sources import Sample, check_reference, load_cadprompt, load_jsonl, wrap_cadprompt_code

__all__ = [
    "MutationGenerator",
    "Sample",
    "check_reference",
    "load_cadprompt",
    "load_jsonl",
    "wrap_cadprompt_code",
]
