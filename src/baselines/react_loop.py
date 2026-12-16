"""Shared ReAct loop: the model proposes code (Thought + Action), the code is run,
and the result goes back to the model as an Observation, for up to
``max_iterations`` steps.

A method subclasses :class:`ReactMethod` and defines ``name``, the opening
messages and the two observations; this loop is the same for all of them.
"""
from __future__ import annotations

import json
import re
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

# Ends the observation after a successful run, in every ReAct method.
SUCCESS_TAIL = (
    "If you are satisfied with the result, respond with `Thought: TERMINATE`.\n"
    "Otherwise, provide a Thought explaining what to improve "
    "followed by an Action with the updated ```python``` code block."
)

NO_CODE_OBSERVATION = (
    "Observation: Your response did not contain a ```python``` code block.\n"
    "Reply with a Thought followed by your Action (a ```python``` code block), "
    "or `Thought: TERMINATE` to accept the last successful result."
)


class ReactMethod:
    name: str = ""
    # Characters of error (or debug) output passed back to the model.
    observation_limit: int = 2000

    def __init__(
        self,
        provider: str,
        model: str,
        api_key: str | None = None,
        temperature: float = 0.0,
        max_tokens: int | None = None,
        timeout: float = 120,
        max_iterations: int = 4,
    ):
        self.provider = provider
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.timeout = timeout
        self.max_iterations = max_iterations
        kwargs: dict[str, Any] = {"api_key": api_key, "temperature": temperature}
        # Unset: the model's own maximum reply length.
        if max_tokens is not None:
            kwargs["max_tokens"] = max_tokens
        self.client = get_model(provider, model, **kwargs)

    # What the model is told: defined by each method.

    def build_messages(self, prompt: str) -> list[tuple[str, str]]:
        raise NotImplementedError

    def success_observation(self, execution_output: str) -> str:
        raise NotImplementedError

    def failure_observation(self, exit_code: Any, error_output: str) -> str:
        raise NotImplementedError

    # The loop.

    def generate(
        self, prompt: str, output_dir: Path, stop: threading.Event | None = None
    ) -> GenerationResult:
        start_time = time.time()
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        output_file = output_dir / OUTPUT_STL_FILENAME
        (output_dir / PROMPT_FILENAME).write_text(prompt, encoding="utf-8")

        conversation = self.build_messages(prompt)
        attempts: list[dict[str, Any]] = []
        last_error: str | None = None
        last_successful_code: str | None = None

        def finish(success: bool, action: str | None, steps: int, error: str | None):
            trace: dict[str, Any] = {**self.describe(), "attempts": attempts}
            if success:
                trace.update({"action": action, "steps_used": steps})
            else:
                trace["last_error"] = error
            _save_json(output_dir / TRACE_FILENAME, trace)
            return GenerationResult(
                success=success,
                error=None if success else error,
                generation_time=time.time() - start_time,
                metadata={
                    "action": action,
                    "steps_used": steps,
                    "llm_calls": [a["llm"] for a in attempts],
                },
            )

        def check_stop():
            if stop is not None and stop.is_set():
                raise Interrupted

        for step in range(1, self.max_iterations + 1):
            response, info = invoke(self.client, conversation)
            check_stop()
            content = response.content if hasattr(response, "content") else str(response)
            conversation.append(("assistant", content))

            action, code = parse_reply(content)
            attempt: dict[str, Any] = {
                "step": step, "action": action, "raw_response": content, "llm": info,
            }

            if action == "terminate":
                attempts.append(attempt)
                if last_successful_code and output_file.exists():
                    return finish(True, "terminate", step, None)
                return finish(
                    False, "terminate", step, "Agent terminated but no successful STL was produced."
                )

            if code is None:
                last_error = "Model response did not contain a code block."
                attempt["error"] = last_error
                attempts.append(attempt)
                conversation.append(("user", NO_CODE_OBSERVATION))
                continue

            execution_code = prepare_code(codestring_refine(code), output_file)
            (output_dir / f"react_attempt_{step}.py").write_text(without_export(execution_code))
            execution_result = run_process(execution_code, timeout=self.timeout)
            check_stop()
            attempt["execution"] = execution_result
            attempts.append(attempt)

            if execution_result.get("exit_code", 1) == 0 and output_file.exists():
                last_successful_code = execution_code
                (output_dir / OUTPUT_PYTHON_FILENAME).write_text(without_export(execution_code))
                conversation.append(
                    ("user", self.success_observation(execution_result.get("output", "")))
                )
            else:
                observation = self.truncate(execution_result.get("output", "") or "No output returned.")
                last_error = f"exit_code={execution_result.get('exit_code')}, observation={observation}"
                conversation.append(
                    ("user", self.failure_observation(execution_result.get("exit_code"), observation))
                )

        if last_successful_code and output_file.exists():
            return finish(True, "max_iterations_reached", self.max_iterations, None)
        return finish(False, None, self.max_iterations, last_error or "ReAct loop ended without success.")

    def truncate(self, text: str) -> str:
        limit = self.observation_limit
        return text if len(text) <= limit else text[:limit] + "\n...[truncated]..."

    def describe(self) -> dict[str, Any]:
        return {
            "method": self.name,
            "provider": self.provider,
            "model": self.model,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens or getattr(self.client, "max_tokens", None),
            "timeout": self.timeout,
            "max_iterations": self.max_iterations,
        }


def parse_reply(text: str) -> tuple[str | None, str | None]:
    """("code", code) if the reply has a ```python``` block, ("terminate", None)
    if it says ``Thought: TERMINATE``, otherwise (None, None)."""
    code_blocks = re.findall(r"```python\s*(.*?)```", text, flags=re.DOTALL)
    code = code_blocks[-1].strip() if code_blocks else None
    if code:
        return "code", code
    if re.search(r"Thought:\s*TERMINATE", text, flags=re.IGNORECASE):
        return "terminate", None
    return None, None


def prepare_code(code: str, output_file: Path) -> str:
    """Keep code that already has ``create_cad`` and an export (only pointing the
    export at ``output_file``); otherwise wrap it in the template."""
    templated = "def create_cad" in code and "cq.exporters.export" in code
    normalized = code.replace('"prediction.stl"', f'"{output_file}"')
    normalized = normalized.replace("'prediction.stl'", f"'{output_file}'")
    if templated:
        return normalized

    cleaned_lines = [
        line for line in normalized.splitlines() if not ("exporters.export" in line and ".stl" in line)
    ]
    body = "\n".join(cleaned_lines).strip()
    if "final_result" not in body:
        body += (
            "\nfinal_result = locals().get('result') or locals().get('model') "
            "or locals().get('shape') or locals().get('part')\n"
            "if final_result is None:\n"
            "    final_result = cq.Workplane('XY')\n"
        )
    indented_body = "\n".join(("    " + line if line.strip() else "    ") for line in body.splitlines())
    return (
        "import sys, os\n"
        "import math\n"
        "import numpy as np\n"
        "import cadquery as cq\n\n"
        "def create_cad()-> cq.Workplane:\n"
        f"{indented_body}\n"
        "    return final_result\n\n"
        "final_result = create_cad()\n"
        f"cq.exporters.export(final_result, '{output_file}')\n"
    )


def _save_json(path: Path, data: dict[str, Any]) -> None:
    path.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")
