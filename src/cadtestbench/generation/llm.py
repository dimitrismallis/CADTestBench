"""Chat-model factory for the generation baselines.

Thin wrapper around the LangChain chat classes used for the paper runs. Provider
packages are imported only when that provider is requested, so a user who runs
only the OpenAI baselines does not need the Anthropic or Nebius packages.
"""
from __future__ import annotations

import os
from typing import Any

PROVIDERS = ("openai", "claude", "nebius")

# Environment variable read for each provider's API key when none is passed.
API_KEY_ENV = {
    "openai": "OPENAI_API_KEY",
    "claude": "ANTHROPIC_API_KEY",
    "nebius": "NEBIUS_API_KEY",
}


def _missing(package: str, extra: str = "generation") -> ImportError:
    return ImportError(
        f"{package} is not installed. Install the generation extra: "
        f"pip install -e '.[{extra}]'"
    )


def get_model(provider: str, model_name: str, **kwargs: Any):
    """Return a LangChain chat model for ``provider`` and ``model_name``.

    ``kwargs`` are passed to the chat class unchanged (``api_key``,
    ``temperature``, ``max_tokens``, ...), as in the paper runs.

    Providers:
      - ``openai``: OpenAI models (GPT-5.2 in the paper), via ``ChatOpenAI``.
      - ``claude``: Anthropic models (Claude Sonnet 4.6), via ``ChatAnthropic``.
      - ``nebius``: Nebius AI Studio (DeepSeek-V3, Qwen3-Coder), via ``ChatNebius``.
    """
    if provider == "openai":
        try:
            from langchain_openai import ChatOpenAI
        except ImportError:
            raise _missing("langchain-openai") from None
        return ChatOpenAI(model=model_name, **kwargs)

    if provider == "claude":
        try:
            from langchain_anthropic import ChatAnthropic
        except ImportError:
            raise _missing("langchain-anthropic") from None
        return ChatAnthropic(model=model_name, **kwargs)

    if provider == "nebius":
        try:
            from langchain_nebius import ChatNebius
        except ImportError:
            raise _missing("langchain-nebius") from None
        api_key = kwargs.pop("api_key", None) or os.getenv(API_KEY_ENV["nebius"])
        return ChatNebius(model=model_name, api_key=api_key, **kwargs)

    raise ValueError(f"Unknown provider {provider!r}; expected one of {PROVIDERS}")
