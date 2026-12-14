"""Single-shot baselines: 10-shots and Skilled.

One LLM call, then the returned CadQuery code is run once. Ported from the
generators used for the paper runs (``agnostic-llm-kshot`` and
``agnostic-llm-skills``); the messages sent to the model are unchanged.
"""
from __future__ import annotations

import time
from pathlib import Path
from typing import Any

from .execution import codestring_refine, run_process
from .llm import get_model
from .prompts import FEW_SHOT_SYSTEM_PROMPT, SINGLE_SHOT_SYSTEM_PROMPT
from .result import (
    OUTPUT_PYTHON_FILENAME,
    OUTPUT_STL_FILENAME,
    PROMPT_FILENAME,
    GenerationResult,
    read_skill,
)

SINGLE_SHOT_VARIANTS = ("10-shots", "Skilled")


class SingleShotGenerator:
    """Ask once for CadQuery code, then run it.

    ``variant`` is ``"10-shots"`` (worked examples in the system prompt) or
    ``"Skilled"`` (the CadQuery skills file sent before the prompt).

    As in the paper runs, ``max_tokens`` is not passed to the chat model: each
    provider's default applies.
    """

    def __init__(
        self,
        variant: str,
        provider: str,
        model: str,
        api_key: str | None = None,
        temperature: float = 0,
        timeout: float = 60,
        **kwargs: Any,
    ):
        if variant not in SINGLE_SHOT_VARIANTS:
            raise ValueError(f"variant must be one of {SINGLE_SHOT_VARIANTS}, got {variant!r}")
        self.variant = variant
        self.provider = provider
        self.model = model
        self.temperature = temperature
        self.timeout = timeout
        self.client = get_model(provider, model, api_key=api_key, temperature=temperature, **kwargs)

    def build_messages(self, prompt: str) -> list[tuple[str, str]]:
        if self.variant == "10-shots":
            return [("system", FEW_SHOT_SYSTEM_PROMPT), ("user", prompt)]
        cadquery_skills = read_skill("cadquery_skills.md")
        return [
            ("system", SINGLE_SHOT_SYSTEM_PROMPT),
            ("user", "Here is a SKILLS.md to help you write CADQuery code\n" + cadquery_skills),
            ("assistant", "ok"),
            ("user", prompt),
        ]

    def generate(self, prompt: str, output_dir: Path) -> GenerationResult:
        start_time = time.time()
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        output_file = output_dir / OUTPUT_STL_FILENAME
        code_file = output_dir / OUTPUT_PYTHON_FILENAME
        prompt_file = output_dir / PROMPT_FILENAME
        prompt_file.write_text(prompt, encoding="utf-8")

        try:
            response = self.client.invoke(self.build_messages(prompt))
            content = response.content
            if content is None:
                raise RuntimeError("API returned empty response")

            refined_code = codestring_refine(content)
            execution_code = self._prepare_execution_code(refined_code, output_file)
            code_file.write_text(execution_code)

            execution_result = run_process(execution_code, timeout=self.timeout)
        except Exception as e:  # API or I/O error: recorded, the run goes on
            return GenerationResult(
                success=False,
                error=f"{type(e).__name__}: {e}",
                generation_time=time.time() - start_time,
            )

        success = execution_result["exit_code"] == 0 and output_file.exists()
        return GenerationResult(
            success=success,
            error=None if success else (
                f"Code execution failed. Exit code: {execution_result['exit_code']}\n"
                f"Output: {execution_result['output']}"
            ),
            generation_time=time.time() - start_time,
            metadata={"execution_output": execution_result["output"]},
        )

    @staticmethod
    def _prepare_execution_code(code: str, output_file: Path) -> str:
        """Point the STL export at ``output_file``, adding one if missing."""
        code = code.replace('"prediction.stl"', f'"{output_file}"')
        code = code.replace("'prediction.stl'", f"'{output_file}'")
        if ".stl" not in code:
            code += f'\n\ncq.exporters.export(final_result, "{output_file}")'
        return "\nimport cadquery as cq\n" + "\n" + code

    def describe(self) -> dict[str, Any]:
        return {
            "method": self.variant,
            "provider": self.provider,
            "model": self.model,
            "temperature": self.temperature,
            "timeout": self.timeout,
        }
