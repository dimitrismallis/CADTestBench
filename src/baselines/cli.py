"""`cadtestbench generate`: run a code-generating baseline on the CADTestBench prompts."""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from .common import Interrupted
from .llm import API_KEY_ENV, PROVIDERS, FatalAPIError, provider_for
from .methods import METHODS
from .react_loop import ReactMethod

DEFAULT_DATASET = "dimitrismallis/CADTestBench"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cadtestbench generate",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description=(
            "Generate CadQuery code for every prompt of a split with one of the paper's\n"
            "baselines, then score it with `cadtestbench evaluate`."
        ),
        epilog=f"""
Methods: {", ".join(METHODS)}
Models in the paper: gpt-5.2, claude-sonnet-4-6, deepseek-ai/DeepSeek-V3-0324 and
Qwen/Qwen3-Coder-480B-A35B-Instruct (the last two through Nebius).

Examples:
  cadtestbench generate React gpt-5.2 --partition abstract --limit 3
  cadtestbench evaluate runs/React/gpt-5.2/Abstract --partition abstract
  cadtestbench generate CADTests claude-sonnet-4-6 --partition detailed --workers 4
        """,
    )
    parser.add_argument("method", choices=METHODS, metavar="METHOD", help="Baseline method, e.g. React.")
    parser.add_argument("model", metavar="MODEL", help="Model name, e.g. gpt-5.2.")
    parser.add_argument("--partition", required=True, choices=("abstract", "detailed"), help="Prompt split.")
    parser.add_argument(
        "--provider", choices=PROVIDERS,
        help="openai, claude or nebius. Default: guessed from the model name.",
    )
    parser.add_argument(
        "--max-tokens", type=int,
        help="Longest reply allowed, in tokens. Default: the model's own maximum.",
    )
    parser.add_argument(
        "--max-iterations", type=int, default=4, help="ReAct steps per sample. Default: 4.",
    )
    parser.add_argument("--out", type=Path, help="Output folder. Default: runs/<method>/<model>/<Split>.")
    parser.add_argument(
        "--dataset", default=DEFAULT_DATASET,
        help=f"Hub id or local Parquet root to read the prompts from. Default: {DEFAULT_DATASET}.",
    )
    parser.add_argument("--limit", type=int, help="Generate only the first N samples.")
    parser.add_argument("--sample-ids", nargs="+", help="Specific sample IDs to generate.")
    parser.add_argument("--workers", type=int, default=1, help="Samples generated in parallel. Default: 1.")
    parser.add_argument(
        "--retry-failed", action="store_true",
        help="Also redo samples whose code failed in an earlier run into the same folder.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    provider = args.provider or provider_for(args.model)
    if provider is None:
        print(f"Error: can't tell the provider of {args.model!r}; pass --provider.", file=sys.stderr)
        return 1
    # Claude also takes a sign-in token (sent as Bearer) in ANTHROPIC_AUTH_TOKEN.
    key_vars = [API_KEY_ENV[provider]] + (["ANTHROPIC_AUTH_TOKEN"] if provider == "claude" else [])
    if not any(os.environ.get(var) for var in key_vars):
        print(f"Error: set {' or '.join(key_vars)} to run {args.model}.", file=sys.stderr)
        return 1

    from .runner import run_generation

    out = args.out or Path("runs") / args.method / args.model.replace("/", "_") / args.partition.capitalize()
    kwargs = {"provider": provider, "model": args.model, "max_tokens": args.max_tokens}
    if issubclass(METHODS[args.method], ReactMethod):
        kwargs["max_iterations"] = args.max_iterations
    try:
        gen = METHODS[args.method](**kwargs)
        run_generation(
            gen,
            args.partition,
            out_dir=out,
            dataset=_dataset_source(args.dataset),
            sample_ids=args.sample_ids,
            limit=args.limit,
            workers=args.workers,
            retry_failed=args.retry_failed,
        )
    except (KeyboardInterrupt, Interrupted):
        return 130
    except (FatalAPIError, ImportError, ValueError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    print(f"Score it with: cadtestbench evaluate {out} --partition {args.partition}")
    return 0


def _dataset_source(raw: str) -> str:
    """Local folders are made absolute; Hub ids pass through."""
    p = Path(raw).expanduser()
    return str(p.resolve()) if p.is_dir() else raw


if __name__ == "__main__":
    sys.exit(main())
