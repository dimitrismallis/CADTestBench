"""Where the reference programs come from, and the check each must pass.

Used by ``generate_mutations`` and ``generate_cadtests``, which take the same
inputs (:func:`add_input_arguments`, :func:`load_samples`).

Every source gives :class:`Sample` records: an id, the design prompt and the
reference CadQuery code. The code must be in the benchmark's form: a
``create_cad()`` function and a top-level ``final_result = create_cad()``.

- :func:`load_cadprompt`: the paper's inputs. The ground-truth programs of
  CADPrompt (downloaded at a pinned commit, or read from a local copy) wrapped
  with :func:`wrap_cadprompt_code`, and the prompts of the CADTestBench dataset.
- :func:`load_jsonl`: your own samples, one JSON object per line with
  ``sample_id``, ``prompt`` and ``code``.
"""
from __future__ import annotations

import argparse
import ast
import io
import json
import os
import re
import tarfile
import urllib.request
from dataclasses import dataclass
from pathlib import Path

from ..constants import default_dataset
from .execution import run_process

# CADPrompt (Alrashedy et al.) at the commit used for the paper. Its files are
# fetched at run time, not redistributed: the repository has no license.
CADPROMPT_REPO = "Kamel773/CAD_Code_Generation"
CADPROMPT_COMMIT = "33dcecd6087ff7b8a4454b1ba4d56504a6364399"

# Sample ids become folder names: no separators, and no "." or "..".
_SAMPLE_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")


@dataclass(frozen=True)
class Sample:
    sample_id: str
    prompt: str
    code: str


def wrap_cadprompt_code(code: str) -> str:
    """Put a CADPrompt ``Python_Code.py`` into the benchmark's form, as the paper did.

    Import, export and ``global`` lines are dropped, the rest is indented into
    ``create_cad()``, which returns ``part`` (CADPrompt's name for the final
    shape), and a fixed header of imports is added.
    """
    filtered_lines = []
    for line in code.splitlines(keepends=True):
        stripped = line.lstrip()
        if (
            stripped.startswith("import ")
            or stripped.startswith("from ")
            or "exporters.export" in stripped
            or ".export(" in stripped
        ):
            continue
        if stripped.startswith("global"):
            continue
        filtered_lines.append("    " + line.rstrip() + "\n" if stripped.strip() else "\n")

    body = "".join(filtered_lines) + "    return part\n"
    return f"""import sys, os
sys.path.insert(0, os.getcwd())
import math
import numpy as np
import cadquery as cq
from typing import List,Tuple

def create_cad() -> cq.Workplane:
{body}
final_result = create_cad()
"""


def load_cadprompt(
    prompts: dict[str, str], cadprompt_dir: Path | None = None
) -> list[Sample]:
    """CADPrompt ground truth for each id in ``prompts`` (id -> prompt text).

    Reads ``<cadprompt_dir>/<id>/Python_Code.py`` when ``cadprompt_dir`` is
    given, otherwise the pinned download in the cache (fetched if missing).
    """
    root = Path(cadprompt_dir) if cadprompt_dir else download_cadprompt()
    samples = []
    for sid, prompt in prompts.items():
        path = root / sid / "Python_Code.py"
        if not path.exists():
            raise FileNotFoundError(f"No CADPrompt ground truth for {sid}: {path} is missing")
        samples.append(Sample(sid, prompt, wrap_cadprompt_code(path.read_text(encoding="utf-8"))))
    return samples


def download_cadprompt(cache_dir: Path | None = None) -> Path:
    """Fetch CADPrompt's ground-truth programs at :data:`CADPROMPT_COMMIT`.

    Only the ``Python_Code.py`` files are kept, in
    ``<cache>/cadprompt-<commit>/<id>/Python_Code.py``. Returns that folder.
    """
    base = Path(cache_dir) if cache_dir else _cache_root()
    root = base / f"cadprompt-{CADPROMPT_COMMIT[:12]}"
    done = root / ".complete"
    if done.exists():
        return root

    url = f"https://codeload.github.com/{CADPROMPT_REPO}/tar.gz/{CADPROMPT_COMMIT}"
    print(f"Downloading the CADPrompt ground truth ({CADPROMPT_REPO} @ {CADPROMPT_COMMIT[:12]})...")
    with urllib.request.urlopen(url, timeout=120) as response:
        data = response.read()
    count = 0
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
        for member in tar.getmembers():
            parts = member.name.split("/")
            # <repo>-<commit>/CADPrompt/<id>/Python_Code.py
            if (
                member.isfile()
                and len(parts) == 4
                and parts[1] == "CADPrompt"
                and parts[3] == "Python_Code.py"
                and _SAMPLE_ID_RE.match(parts[2])
            ):
                target = root / parts[2] / "Python_Code.py"
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(tar.extractfile(member).read())
                count += 1
    if count == 0:
        raise RuntimeError(f"No ground-truth programs found in {url}")
    done.write_text(f"{count}\n")
    print(f"Saved {count} programs to {root}")
    return root


def load_jsonl(path: Path) -> list[Sample]:
    """Samples from a JSONL file: one ``{"sample_id", "prompt", "code"}`` per line."""
    samples, seen = [], set()
    for n, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
            sample = Sample(str(record["sample_id"]), record["prompt"], record["code"])
        except (json.JSONDecodeError, KeyError, TypeError) as e:
            raise ValueError(
                f"{path}, line {n}: expected an object with sample_id, prompt and code ({e})"
            ) from None
        if not _SAMPLE_ID_RE.match(sample.sample_id):
            raise ValueError(
                f"{path}, line {n}: sample_id {sample.sample_id!r} must start with a letter or "
                "digit and use only letters, digits, '.', '_' and '-' (it becomes a folder name)"
            )
        if sample.sample_id in seen:
            raise ValueError(f"{path}, line {n}: sample_id {sample.sample_id!r} appears twice")
        seen.add(sample.sample_id)
        samples.append(sample)
    return samples


def check_reference(code: str, stl_path: Path, timeout: float = 300) -> str | None:
    """Check ``code`` is in the benchmark's form and builds a solid.

    Returns ``None`` if it passes (and writes the shape to ``stl_path``),
    otherwise the reason it fails.
    """
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return f"The code does not parse: {e}"
    has_create_cad = any(
        isinstance(node, ast.FunctionDef) and node.name == "create_cad" for node in tree.body
    )
    sets_final_result = any(
        isinstance(node, (ast.Assign, ast.AnnAssign))
        and any(
            isinstance(t, ast.Name) and t.id == "final_result"
            for t in (node.targets if isinstance(node, ast.Assign) else [node.target])
        )
        for node in tree.body
    )
    missing = [
        what
        for what, ok in (
            ("a create_cad() function", has_create_cad),
            ("a top-level `final_result = create_cad()`", sets_final_result),
        )
        if not ok
    ]
    if missing:
        return "The code needs " + " and ".join(missing) + "."

    check = f"""

import cadquery as _cq
_shape = final_result
if isinstance(_shape, _cq.Workplane):
    _solids = _shape.solids().vals()
elif hasattr(_shape, "Solids"):
    _solids = _shape.Solids()
else:
    raise TypeError(f"final_result is a {{type(_shape).__name__}}, not a CadQuery shape")
if not _solids:
    raise ValueError("final_result contains no solid")
_cq.exporters.export(_shape, {str(stl_path)!r})
"""
    result = run_process(code + check, timeout=timeout)
    if result["exit_code"] != 0 or not Path(stl_path).exists():
        return "The code did not run: " + str(result["output"])[-2000:]
    return None


def _cache_root() -> Path:
    xdg = os.environ.get("XDG_CACHE_HOME")
    return (Path(xdg) if xdg else Path.home() / ".cache") / "cadtestbench"


INPUT_HELP = """
Input (default): the CADPrompt ground truth with the CADTestBench prompts, as in the
paper. It is downloaded once from GitHub, or read from --cadprompt.
With --input: a JSONL file, one {"sample_id", "prompt", "code"} per line. The code
must define create_cad() and set final_result = create_cad().
"""


def add_input_arguments(parser: argparse.ArgumentParser) -> None:
    """The options that choose the samples: --input or --cadprompt, --partition,
    --dataset, --sample-ids and --limit."""
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--input", type=Path, help="JSONL file of your own samples.")
    source.add_argument(
        "--cadprompt", type=Path,
        help="Local CADPrompt folder (<id>/Python_Code.py) instead of the download.",
    )
    parser.add_argument(
        "--partition", default="abstract", choices=("abstract", "detailed"),
        help="Which CADTestBench prompt goes with each CADPrompt program. Default: abstract.",
    )
    parser.add_argument(
        "--dataset", default=default_dataset,
        help=f"Hub id or local Parquet root to read the prompts from. Default: {default_dataset}.",
    )
    parser.add_argument("--limit", type=int, help="Use only the first N samples.")
    parser.add_argument("--sample-ids", nargs="+", help="Specific sample IDs to use.")


def load_samples(args: argparse.Namespace) -> tuple[list[Sample], dict]:
    """The samples the options of :func:`add_input_arguments` choose, after
    --sample-ids and --limit, and how to record their source in config.json."""
    if args.input:
        by_id = {s.sample_id: s for s in load_jsonl(args.input)}
        ids = _select(list(by_id), args.sample_ids, args.limit, f"{args.input}")
        return [by_id[sid] for sid in ids], {"input": str(args.input)}

    from ..data_source import HFDatasetSource, resolve_dataset_source

    dataset = resolve_dataset_source(args.dataset)
    source = HFDatasetSource(dataset, args.partition)
    ids = _select(source.sample_ids(), args.sample_ids, args.limit, f"the {args.partition} split")
    samples = load_cadprompt({sid: source.prompt_for(sid) for sid in ids}, args.cadprompt)
    return samples, {
        "input": "cadprompt",
        "cadprompt": str(args.cadprompt) if args.cadprompt else f"github@{CADPROMPT_COMMIT}",
        "dataset": dataset,
        "partition": args.partition,
    }


def _select(ids: list[str], wanted: list[str] | None, limit: int | None, where: str) -> list[str]:
    """``wanted`` (in its order) if given, otherwise all ``ids``; then the first ``limit``."""
    if wanted:
        known = set(ids)
        unknown = [sid for sid in wanted if sid not in known]
        if unknown:
            raise ValueError(f"Sample ids not in {where}: {unknown}")
        ids = list(wanted)
    return ids if limit is None else ids[:limit]
