"""`cadtestbench generate_cadtests`: write CADTests for reference CadQuery programs."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from cadtestbench.generation.llm import PROVIDERS, FatalAPIError, missing_api_key
from cadtestbench.generation.runner import Interrupted
from cadtestbench.generation.sources import INPUT_HELP, add_input_arguments, load_samples


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cadtestbench generate_cadtests",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description=(
            "Ask an LLM for CADTests of reference CadQuery programs: tests of the design\n"
            "prompt that pass on the reference and catch its reviewed mutations (made with\n"
            "`cadtestbench generate_mutations`, then reviewed). With --no-mutations, the tests\n"
            "that pass on the reference, with no refinement."
        ),
        epilog=INPUT_HELP + """
The released CADTestBench tests were made with claude-sonnet-4-6.

Examples:
  cadtestbench generate_cadtests --provider anthropic --model claude-sonnet-4-6 \\
      --mutations runs/mutations/gpt-4.1 --limit 3
  cadtestbench generate_cadtests --provider anthropic --model claude-sonnet-4-6 \\
      --mutations runs/mutations/gpt-4.1 --input my_programs.jsonl --workers 4
  cadtestbench generate_cadtests --provider anthropic --model claude-sonnet-4-6 \\
      --no-mutations --limit 3
        """,
    )
    parser.add_argument("--provider", required=True, choices=PROVIDERS, help="Who serves the model.")
    parser.add_argument("--model", required=True, help="Model name as the provider gives it, e.g. claude-sonnet-4-6.")
    mutations = parser.add_mutually_exclusive_group(required=True)
    mutations.add_argument(
        "--mutations", type=Path,
        help=(
            "Output folder of generate_mutations, the one holding generated_models/. Only mutations "
            "with \"human_eval\": true are used. A sample with no mutations there fails."
        ),
    )
    mutations.add_argument(
        "--no-mutations", action="store_true",
        help="Write tests without mutations: keep those that pass on the reference, with no refinement rounds.",
    )
    add_input_arguments(parser)
    parser.add_argument(
        "--scale-augmentations", action=argparse.BooleanOptionalAction, default=None,
        help=(
            "Also scale the moved copies of each model the tests run on. Default: on for the "
            "abstract prompts, whose tests must not depend on size, and off otherwise (as in the paper)."
        ),
    )
    parser.add_argument(
        "--max-tokens", type=int,
        help="Longest reply allowed, in tokens. Default: the model's own maximum.",
    )
    parser.add_argument(
        "--out", type=Path,
        help=(
            "Output folder. Default: runs/cadtests/<model>/<Abstract|Detailed>, or <input name> with "
            "--input; <model>_no_mutations with --no-mutations."
        ),
    )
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
    if args.mutations is not None and not args.mutations.is_dir():
        print(f"Error: --mutations {args.mutations} is not a folder.", file=sys.stderr)
        return 1

    from cadtestbench.generation.runner import run_samples

    from .generator import CADTestGenerator, mutations_file

    scale = args.scale_augmentations
    if scale is None:
        scale = not args.input and args.partition == "abstract"
    split = args.input.stem if args.input else args.partition.capitalize()
    name = args.model.replace("/", "_") + ("_no_mutations" if args.no_mutations else "")
    out = args.out or Path("runs") / "cadtests" / name / split
    try:
        samples, source_info = load_samples(args)
        if args.mutations is not None:
            missing = [s.sample_id for s in samples if mutations_file(args.mutations, s.sample_id) is None]
            if samples and len(missing) == len(samples):
                print(
                    f"Error: no mutations in {args.mutations} for any of the {len(samples)} samples. "
                    "Pass the output folder of generate_mutations, which holds "
                    "generated_models/<sample_id>/mutations/generated_mutations.json, "
                    "or use --no-mutations.",
                    file=sys.stderr,
                )
                return 1
            if missing:
                shown = ", ".join(missing[:5]) + (", ..." if len(missing) > 5 else "")
                print(
                    f"Warning: {len(missing)} of {len(samples)} samples have no mutations in "
                    f"{args.mutations} and will fail: {shown}",
                    file=sys.stderr,
                )
        gen = CADTestGenerator(
            provider=args.provider,
            model=args.model,
            mutations_dir=args.mutations,
            max_tokens=args.max_tokens,
            scale_augmentations=scale,
        )
        summary = run_samples(
            gen,
            {s.sample_id: s for s in samples},
            out,
            settings=gen.describe(),
            extra_config=source_info,
            label=f"CADTests / {args.model}" + (" without mutations" if args.no_mutations else ""),
            workers=args.workers,
            retry_failed=args.retry_failed,
        )
    except (KeyboardInterrupt, Interrupted):
        return 130
    except (FatalAPIError, ImportError, ValueError, OSError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    if summary["successful"]:
        print(f"The tests are in {out}/generated_models/*/generated_assertions.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
