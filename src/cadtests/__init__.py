"""Write CADTests for reference CadQuery programs (``cadtestbench generate_cadtests``).

Stage 2 of building CADTests, after ``generate_mutations``: tests that pass on
the reference and catch its reviewed mutations. ``generator.py`` holds the
procedure, ``prompts.py`` and ``system_prompt.md`` the paper's prompts, and
``harness.py`` how tests are run and read back.
"""
from .generator import CADTestGenerator, load_mutations, mutations_file

__all__ = ["CADTestGenerator", "load_mutations", "mutations_file"]
