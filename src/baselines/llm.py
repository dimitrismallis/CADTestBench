"""Chat models: creation, calls with retries, and what each call used.

The LangChain chat classes are the ones used for the paper runs. Provider
packages are imported only when that provider is requested.
"""
from __future__ import annotations

import os
import random
import time
from typing import Any

PROVIDERS = ("openai", "claude", "nebius")

# Environment variable read for each provider's API key when none is passed.
API_KEY_ENV = {
    "openai": "OPENAI_API_KEY",
    "claude": "ANTHROPIC_API_KEY",
    "nebius": "NEBIUS_API_KEY",
}

# Seconds to wait before each retry of a rate-limited or failed call.
RETRY_DELAYS = (2, 4, 8, 16, 32, 60, 60, 60)


def provider_for(model: str) -> str | None:
    """Guess the provider from the model name: gpt-* and o<digit>* are OpenAI,
    claude-* is Anthropic, and org/model names (as on Hugging Face) are Nebius."""
    name = model.lower()
    if name.startswith("gpt") or (name[:1] == "o" and name[1:2].isdigit()):
        return "openai"
    if name.startswith("claude"):
        return "claude"
    if "/" in name:
        return "nebius"
    return None


class FatalAPIError(Exception):
    """The provider rejected the key or the model: no sample can succeed, so the run stops."""


class APIError(Exception):
    """A call failed for this sample only. The sample is not recorded and is redone on the next run."""


def get_model(provider: str, model_name: str, **kwargs: Any):
    """Return a LangChain chat model; ``kwargs`` (api_key, temperature, max_tokens) pass through.

    Providers: ``openai`` (GPT-5.2), ``claude`` (Claude Sonnet 4.6), ``nebius``
    (DeepSeek-V3, Qwen3-Coder on Nebius AI Studio).
    """
    try:
        if provider == "openai":
            from langchain_openai import ChatOpenAI

            return ChatOpenAI(model=model_name, **kwargs)
        if provider == "claude":
            from langchain_anthropic import ChatAnthropic

            return ChatAnthropic(model=model_name, **kwargs)
        if provider == "nebius":
            from langchain_nebius import ChatNebius

            api_key = kwargs.pop("api_key", None) or os.getenv(API_KEY_ENV["nebius"])
            return ChatNebius(model=model_name, api_key=api_key, **kwargs)
    except ImportError as e:
        raise ImportError(
            f"{e.name} is not installed. Install the baselines extra: pip install -e '.[baselines]'"
        ) from None
    raise ValueError(f"Unknown provider {provider!r}; expected one of {PROVIDERS}")


def invoke(client: Any, messages: list) -> tuple[Any, dict[str, Any]]:
    """Call ``client`` with ``messages``; return the response and what the call used.

    Rate limits, timeouts and server errors are retried with growing waits.
    Rejected keys or unknown models raise :class:`FatalAPIError`; any other
    failure raises :class:`APIError`. The messages are never changed.
    """
    for attempt in range(len(RETRY_DELAYS) + 1):
        try:
            response = client.invoke(messages)
            return response, call_info(response)
        except Exception as e:
            status = _status_code(e)
            if status in (401, 403, 404):
                raise FatalAPIError(
                    f"The provider rejected the request ({status}): {e}. "
                    "Check the API key and the model name."
                ) from e
            if not _is_transient(e, status) or attempt == len(RETRY_DELAYS):
                raise APIError(f"{type(e).__name__}: {e}") from e
            time.sleep(RETRY_DELAYS[attempt] + random.random())
    raise AssertionError("unreachable")


def call_info(response: Any) -> dict[str, Any]:
    """Model version the provider reports, token counts, and why the reply ended."""
    meta = getattr(response, "response_metadata", None) or {}
    usage = getattr(response, "usage_metadata", None) or {}
    reason = meta.get("finish_reason") or meta.get("stop_reason")
    return {
        "model": meta.get("model_name") or meta.get("model"),
        "input_tokens": usage.get("input_tokens"),
        "output_tokens": usage.get("output_tokens"),
        "stop_reason": reason,
        # The reply was cut off by max_tokens.
        "hit_token_limit": reason in ("length", "max_tokens"),
    }


def _status_code(e: Exception) -> int | None:
    status = getattr(e, "status_code", None)
    if status is None:
        status = getattr(getattr(e, "response", None), "status_code", None)
    return status if isinstance(status, int) else None


def _is_transient(e: Exception, status: int | None) -> bool:
    if status is None:
        name = type(e).__name__
        return "Timeout" in name or "Connection" in name
    return status in (408, 409, 429) or status >= 500
