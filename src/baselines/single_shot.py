"""Shared loop of the single-shot methods: one LLM call, then the code is run once.

A method subclasses :class:`SingleShotMethod` and defines ``name`` and
``build_messages``.
"""
from __future__ import annotations

import json
import threading
import time
from pathlib import Path
from typing import Any

from cadtestbench.generation.execution import codestring_refine, run_process
from cadtestbench.generation.llm import get_model, invoke
from cadtestbench.generation.runner import GenerationResult, Interrupted

from .common import (
    OUTPUT_PYTHON_FILENAME,
    OUTPUT_STL_FILENAME,
    PROMPT_FILENAME,
    TRACE_FILENAME,
    without_export,
)


class SingleShotMethod:
    name: str = ""

    def __init__(
        self,
        provider: str,
        model: str,
        api_key: str | None = None,
        temperature: float = 0,
        timeout: float = 60,
        max_tokens: int | None = None,
    ):
        self.provider = provider
        self.model = model
        self.temperature = temperature
        self.timeout = timeout
        self.max_tokens = max_tokens
        kwargs: dict[str, Any] = {"api_key": api_key, "temperature": temperature}
        # Unset: the model's own maximum reply length.
        if max_tokens is not None:
            kwargs["max_tokens"] = max_tokens
        self.client = get_model(provider, model, **kwargs)

    def build_messages(self, prompt: str) -> list[tuple[str, str]]:
        raise NotImplementedError

    def generate(
        self, prompt: str, output_dir: Path, stop: threading.Event | None = None
    ) -> GenerationResult:
        start_time = time.time()
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        output_file = output_dir / OUTPUT_STL_FILENAME
        (output_dir / PROMPT_FILENAME).write_text(prompt, encoding="utf-8")

        response, info = invoke(self.client, self.build_messages(prompt))
        if stop is not None and stop.is_set():
            raise Interrupted
        content = response.content
        _save_json(output_dir / TRACE_FILENAME, {
            **self.describe(), "raw_response": content, "llm": info,
        })

        try:
            if content is None:
                raise RuntimeError("API returned empty response")
            execution_code = self.prepare_code(codestring_refine(content), output_file)
            (output_dir / OUTPUT_PYTHON_FILENAME).write_text(without_export(execution_code))
            execution_result = run_process(execution_code, timeout=self.timeout)
        except Exception as e:
            return GenerationResult(
                success=False,
                error=f"{type(e).__name__}: {e}",
                generation_time=time.time() - start_time,
                metadata={"llm_calls": [info]},
            )
        if stop is not None and stop.is_set():
            raise Interrupted

        success = execution_result["exit_code"] == 0 and output_file.exists()
        return GenerationResult(
            success=success,
            error=None if success else (
                f"Code execution failed. Exit code: {execution_result['exit_code']}\n"
                f"Output: {execution_result['output']}"
            ),
            generation_time=time.time() - start_time,
            metadata={"llm_calls": [info]},
        )

    @staticmethod
    def prepare_code(code: str, output_file: Path) -> str:
        """Point the STL export at ``output_file``, adding one if missing."""
        code = code.replace('"prediction.stl"', f'"{output_file}"')
        code = code.replace("'prediction.stl'", f"'{output_file}'")
        if ".stl" not in code:
            code += f'\n\ncq.exporters.export(final_result, "{output_file}")'
        return "\nimport cadquery as cq\n" + "\n" + code

    def describe(self) -> dict[str, Any]:
        return {
            "method": self.name,
            "provider": self.provider,
            "model": self.model,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens or getattr(self.client, "max_tokens", None),
            "timeout": self.timeout,
        }


def _save_json(path: Path, data: dict[str, Any]) -> None:
    path.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")
