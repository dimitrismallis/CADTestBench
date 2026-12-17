"""Shared by the generation commands: ``generate_baselines`` (``baselines``),
``generate_mutations`` (``mutations``) and ``generate_cadtests`` (``cadtests``).

- ``llm``: chat models, calls with retries, and what each call used.
- ``execution``: run generated CadQuery code in a child process.
- ``runner``: run a generator over many samples, with workers, resume and a summary.

Needs the ``baselines`` extra: ``pip install -e '.[baselines]'``.
"""
