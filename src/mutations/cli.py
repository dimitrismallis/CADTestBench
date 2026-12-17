"""`cadtestbench generate_mutations`: write requirement-breaking mutations of reference CadQuery programs."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from cadtestbench.generation.llm import PROVIDERS, FatalAPIError, missing_api_key
from cadtestbench.generation.runner import Interrupted
from cadtestbench.generation.sources import INPUT_HELP, add_input_arguments, load_samples


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cadtestbench generate_mutations",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description=(
            "Ask an LLM for mutations of reference CadQuery programs: variants that each\n"
            "break a requirement of the design prompt. They are the first step of building\n"
            "CADTests, which must pass on the reference and fail on its mutations."
        ),
        epilog=INPUT_HELP + """
Examples:
  cadtestbench generate_mutations --provider openai --model gpt-4.1 --limit 3
  cadtestbench generate_mutations --provider anthropic --model claude-sonnet-4-6 --input my_samples.jsonl
        """,
    )
    parser.add_argument("--provider", required=True, choices=PROVIDERS, help="Who serves the model.")
    parser.add_argument("--model", required=True, help="Model name as the provider gives it, e.g. gpt-4.1.")
    add_input_arguments(parser)
    parser.add_argument(
        "--max-tokens", type=int,
        help="Longest reply allowed, in tokens. Default: the model's own maximum.",
    )
    parser.add_argument("--out", type=Path, help="Output folder. Default: runs/mutations/<model>.")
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
        samples, source_info = load_samples(args)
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


if __name__ == "__main__":
    sys.exit(main())
