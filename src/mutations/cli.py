"""`cadtestbench mutate`: write requirement-breaking mutations of reference CadQuery programs."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from cadtestbench.constants import default_dataset
from cadtestbench.generation.llm import PROVIDERS, FatalAPIError, missing_api_key
from cadtestbench.generation.runner import Interrupted


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cadtestbench mutate",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description=(
            "Ask an LLM for mutations of reference CadQuery programs: variants that each\n"
            "break a requirement of the design prompt. They are the first step of building\n"
            "CADTests, which must pass on the reference and fail on its mutations."
        ),
        epilog="""
Input (default): the CADPrompt ground truth with the CADTestBench prompts, as in the
paper. It is downloaded once from GitHub, or read from --cadprompt.
With --input: a JSONL file, one {"sample_id", "prompt", "code"} per line. The code
must define create_cad() and set final_result = create_cad().

Examples:
  cadtestbench mutate --provider openai --model gpt-4.1 --limit 3
  cadtestbench mutate --provider anthropic --model claude-sonnet-4-6 --input my_samples.jsonl
        """,
    )
    parser.add_argument("--provider", required=True, choices=PROVIDERS, help="Who serves the model.")
    parser.add_argument("--model", required=True, help="Model name as the provider gives it, e.g. gpt-4.1.")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--input", type=Path, help="JSONL file of your own samples.")
    source.add_argument(
        "--cadprompt", type=Path,
        help="Local CADPrompt folder (<id>/Python_Code.py) instead of the download.",
    )
    parser.add_argument(
        "--partition", default="abstract", choices=("abstract", "detailed"),
        help="Which CADTestBench prompt goes with each CADPrompt program. Default: abstract (the paper's).",
    )
    parser.add_argument(
        "--dataset", default=default_dataset,
        help=f"Hub id or local Parquet root to read the prompts from. Default: {default_dataset}.",
    )
    parser.add_argument(
        "--max-tokens", type=int,
        help="Longest reply allowed, in tokens. Default: the model's own maximum.",
    )
    parser.add_argument("--out", type=Path, help="Output folder. Default: runs/mutations/<model>.")
    parser.add_argument("--limit", type=int, help="Use only the first N samples.")
    parser.add_argument("--sample-ids", nargs="+", help="Specific sample IDs to use.")
    parser.add_argument("--workers", type=int, default=1, help="Samples processed in parallel. Default: 1.")
    parser.add_argument(
        "--retry-failed", action="store_true",
        help="Also redo samples that failed in an earlier run into the same folder.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    missing = missing_api_key(args.provider)
    if missing:
        print(f"Error: set {missing} to run {args.model}.", file=sys.stderr)
        return 1

    from cadtestbench.generation.runner import run_samples

    from .generator import MutationGenerator

    out = args.out or Path("runs") / "mutations" / args.model.replace("/", "_")
    try:
        samples, source_info = _load_samples(args)
        gen = MutationGenerator(provider=args.provider, model=args.model, max_tokens=args.max_tokens)
        summary = run_samples(
            gen,
            {s.sample_id: s for s in samples},
            out,
            settings=gen.describe(),
            extra_config=source_info,
            label=f"Mutations / {args.model}",
            workers=args.workers,
            retry_failed=args.retry_failed,
        )
    except (KeyboardInterrupt, Interrupted):
        return 130
    except (FatalAPIError, ImportError, ValueError, OSError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    if summary["successful"]:
        print(
            f"Review the mutations in {out}/generated_models/*/mutations/generated_mutations.json: "
            'set "human_eval": false on any that does not break the prompt.'
        )
    return 0


def _load_samples(args: argparse.Namespace) -> tuple[list, dict]:
    """The samples to mutate, after --sample-ids and --limit, and how to record their source."""
    from .sources import CADPROMPT_COMMIT, load_cadprompt, load_jsonl

    if args.input:
        samples = load_jsonl(args.input)
        by_id = {s.sample_id: s for s in samples}
        ids = _select(list(by_id), args.sample_ids, args.limit, f"{args.input}")
        return [by_id[sid] for sid in ids], {"input": str(args.input)}

    from cadtestbench.data_source import HFDatasetSource, resolve_dataset_source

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


if __name__ == "__main__":
    sys.exit(main())
