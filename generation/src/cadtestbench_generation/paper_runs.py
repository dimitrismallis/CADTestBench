"""Settings of the paper's generation baselines.

Taken from the ``config.json`` saved with each paper run. Method and planner
names match the folders under ``baselines/``.

``timeout`` is the time limit, in seconds, for running the generated code once;
it does not limit the LLM call.
"""
from __future__ import annotations

from typing import Any

from .methods import METHODS

PLANNERS: dict[str, dict[str, str]] = {
    "GPT-5.2": {"provider": "openai", "model": "gpt-5.2"},
    "Claude-4.6-Sonnet": {"provider": "claude", "model": "claude-sonnet-4-6"},
    "DeepSeek-V3": {"provider": "nebius", "model": "deepseek-ai/DeepSeek-V3-0324"},
    "Qwen3-Coder-480B": {"provider": "nebius", "model": "Qwen/Qwen3-Coder-480B-A35B-Instruct"},
}

# Defaults per method, used for planners outside the paper table.
METHOD_DEFAULTS: dict[str, dict[str, Any]] = {
    "10-shots": {"temperature": 0, "max_tokens": 15000, "timeout": 60},
    "Skilled": {"temperature": 0, "max_tokens": 15000, "timeout": 60},
    "React": {"temperature": 0, "max_iterations": 4, "max_tokens": 2000, "timeout": 120},
    "CADTests": {"temperature": 0, "max_iterations": 4, "max_tokens": 15000, "timeout": 120},
    "CADTests_Log": {"temperature": 0, "max_iterations": 4, "max_tokens": 15000, "timeout": 120},
}

# Claude's single-shot paper runs set no max_tokens, and the LangChain version of
# the time capped replies at 1024 tokens: about 6% of them were cut off. They run
# here with 15000, as the CADTests runs did; pass --max-tokens 1024 to match the
# paper. GPT-5.2's single-shot runs had no cap and still have none.
CLAUDE_SINGLE_SHOT_PAPER_MAX_TOKENS = 1024

# (method, planner) -> settings; an "abstract"/"detailed" key overrides for that split.
PAPER_RUNS: dict[tuple[str, str], dict[str, Any]] = {
    ("10-shots", "GPT-5.2"): {"temperature": 0, "timeout": 60, "detailed": {"timeout": 120}},
    ("10-shots", "Claude-4.6-Sonnet"): {"temperature": 0, "max_tokens": 15000, "timeout": 60},
    ("Skilled", "GPT-5.2"): {"temperature": 0, "timeout": 60},
    ("Skilled", "Claude-4.6-Sonnet"): {"temperature": 0, "max_tokens": 15000, "timeout": 60},
    ("React", "GPT-5.2"): {"temperature": 0, "max_iterations": 4, "max_tokens": 2000, "timeout": 120},
    ("React", "Claude-4.6-Sonnet"): {
        "temperature": 0, "max_iterations": 4, "max_tokens": 2000, "timeout": 120,
        "abstract": {"max_tokens": 15000, "timeout": 3000},
    },
    # No config was saved for the DeepSeek abstract run; the detailed run's settings are used.
    ("React", "DeepSeek-V3"): {"temperature": 0, "max_iterations": 4, "max_tokens": 20000, "timeout": 120},
    ("React", "Qwen3-Coder-480B"): {"temperature": 0, "max_iterations": 4, "max_tokens": 20000, "timeout": 120},
    ("CADTests", "GPT-5.2"): {"temperature": 0, "max_iterations": 4, "max_tokens": 15000, "timeout": 120},
    ("CADTests", "Claude-4.6-Sonnet"): {"temperature": 0, "max_iterations": 4, "max_tokens": 15000, "timeout": 120},
    ("CADTests_Log", "GPT-5.2"): {"temperature": 0, "max_iterations": 4, "max_tokens": 15000, "timeout": 120},
    ("CADTests_Log", "Claude-4.6-Sonnet"): {"temperature": 0, "max_iterations": 4, "max_tokens": 15000, "timeout": 120},
}


def _canonical(name: str, choices) -> str | None:
    for c in choices:
        if c.lower() == name.lower():
            return c
    return None


def resolve_settings(
    method: str,
    planner: str,
    partition: str,
    provider: str | None = None,
    model: str | None = None,
    max_tokens: int | None = None,
) -> dict[str, Any]:
    """Return the settings for one run.

    Paper (method, planner) pairs get the paper settings. Any other planner
    needs ``provider`` and ``model`` and uses the method defaults.
    ``provider``, ``model`` and ``max_tokens`` override the table.
    """
    m = _canonical(method, METHODS)
    if m is None:
        raise ValueError(f"Unknown method {method!r}; expected one of {tuple(METHODS)}")
    p = _canonical(planner, PLANNERS) or planner

    if (m, p) in PAPER_RUNS:
        base = dict(PAPER_RUNS[(m, p)])
        split_override = base.pop(partition, {})
        base.pop("abstract", None)
        base.pop("detailed", None)
        base.update(split_override)
        paper_run = True
    else:
        base = dict(METHOD_DEFAULTS[m])
        paper_run = False
    if max_tokens is not None:
        base["max_tokens"] = max_tokens

    planner_info = PLANNERS.get(p, {})
    resolved_provider = provider or planner_info.get("provider")
    resolved_model = model or planner_info.get("model")
    if not resolved_provider or not resolved_model:
        raise ValueError(
            f"Planner {planner!r} is not one of the paper planners {tuple(PLANNERS)}; "
            "pass --provider and --model."
        )
    return {
        "method": m,
        "planner": p,
        "partition": partition,
        "provider": resolved_provider,
        "model": resolved_model,
        "paper_settings": paper_run and not (provider or model or max_tokens is not None),
        **base,
    }
