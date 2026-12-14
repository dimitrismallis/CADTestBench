"""ReAct baselines: React, CADTests and CADTests + Log.

The model proposes CadQuery code (Thought + Action), the code is run, and the
result goes back to the model as an Observation, for up to ``max_iterations``
steps. The three variants share this loop and differ only in their prompts:

- ``React``: plain ReAct with the CadQuery skills file.
- ``CADTests``: the model also writes assertions on the final object; a failed
  assertion is reported to it as such.
- ``CADTests_Log``: CADTests plus ``print()`` debug output after each build
  step, which is passed back to the model after a successful run.

Ported from the generators used for the paper runs (``react-agnostic``,
``react-cadtests-separate``, ``react-cadtests-print``); the messages sent to the
model are unchanged.
"""
from __future__ import annotations

import json
import re
import time
from pathlib import Path
from typing import Any

from .execution import codestring_refine, run_process
from .llm import get_model
from .prompts import CADTESTS_LOG_SYSTEM_PROMPT, CADTESTS_SYSTEM_PROMPT, REACT_SYSTEM_PROMPT
from .result import (
    OUTPUT_PYTHON_FILENAME,
    OUTPUT_STL_FILENAME,
    PROMPT_FILENAME,
    TRACE_FILENAME,
    GenerationResult,
    read_skill,
)

REACT_VARIANTS = ("React", "CADTests", "CADTests_Log")

_SUCCESS_TAIL = (
    "If you are satisfied with the result, respond with `Thought: TERMINATE`.\n"
    "Otherwise, provide a Thought explaining what to improve "
    "followed by an Action with the updated ```python``` code block."
)


class ReactGenerator:
    """ReAct loop over CadQuery code; see the module docstring for the variants."""

    def __init__(
        self,
        variant: str,
        provider: str,
        model: str,
        api_key: str | None = None,
        temperature: float = 0.0,
        max_tokens: int | None = None,
        timeout: float = 120,
        max_iterations: int = 4,
        **kwargs: Any,
    ):
        if variant not in REACT_VARIANTS:
            raise ValueError(f"variant must be one of {REACT_VARIANTS}, got {variant!r}")
        self.variant = variant
        self.provider = provider
        self.model = model
        self.temperature = temperature
        # Defaults of the original generators: 2000 (React), 4096 (CADTests*).
        if max_tokens is None:
            max_tokens = 2000 if variant == "React" else 4096
        self.max_tokens = max_tokens
        self.timeout = timeout
        self.max_iterations = max_iterations
        self.observation_limit = 1200 if variant == "React" else 2000
        self.client = get_model(
            provider=provider,
            model_name=model,
            api_key=api_key,
            temperature=temperature,
            max_tokens=max_tokens,
            **kwargs,
        )

    # ------------------------------------------------------------------ prompts

    def build_messages(self, prompt: str) -> list[tuple[str, str]]:
        cadquery_skills = read_skill("cadquery_skills.md")
        request = f"Design a 3D model for the following request:\n\n{prompt}\n\n"

        if self.variant == "React":
            return [
                ("system", REACT_SYSTEM_PROMPT),
                ("user", "Here is a SKILLS.md to help you write CADQuery code\n" + cadquery_skills),
                ("assistant", "ok"),
                (
                    "user",
                    request
                    + "Respond with a Thought followed by your Action (a ```python``` code block).",
                ),
            ]

        assert_skills = read_skill("assert_skill.md")
        if self.variant == "CADTests":
            system = CADTESTS_SYSTEM_PROMPT
            ack = "Understood. I will write thorough assertions on the full final object."
            instructions = (
                "Decompose the object into steps in your Thought. Then provide your Action "
                "with a ```python``` code block. Place all assertions at the end in a "
                "'Final object verification' block — do not assert intermediate steps."
            )
        else:  # CADTests_Log
            system = CADTESTS_LOG_SYSTEM_PROMPT
            ack = (
                "Understood. I will write debug print statements after each intermediate "
                "step and thorough assertions on the full final object."
            )
            instructions = (
                "Decompose the object into steps in your Thought. Then provide your Action "
                "with a ```python``` code block. After each construction step, add debug "
                "print() statements that query the geometry at that point (bounding box, "
                "volume, face counts, PASS/MISMATCH). Place all assert statements at the "
                "end in a 'Final object verification' block."
            )
        return [
            ("system", system),
            ("user", "Here is a CadQuery API reference to help you write CADQuery code:\n\n" + cadquery_skills),
            ("assistant", "Understood. I will follow the CadQuery API reference."),
            ("user", "Here is an assertion reference for verifying CAD geometry:\n\n" + assert_skills),
            ("assistant", ack),
            ("user", request + instructions),
        ]

    def success_observation(self, execution_output: str) -> str:
        if self.variant == "React":
            return "Observation: Execution succeeded.\n" + _SUCCESS_TAIL
        if self.variant == "CADTests":
            return "Observation: Execution succeeded — all assertions passed.\n" + _SUCCESS_TAIL

        debug_output = execution_output.strip()
        debug_section = (
            f"Debug output from intermediate steps:\n{self._truncate(debug_output)}\n\n"
            if debug_output
            else ""
        )
        mismatch_hint = (
            "WARNING: Some intermediate debug prints reported MISMATCH. "
            "Review them carefully — a step may have produced wrong geometry "
            "even though final assertions passed. Consider fixing the issue.\n\n"
            if "MISMATCH" in debug_output
            else ""
        )
        return (
            "Observation: Execution succeeded — all assertions passed.\n\n"
            f"{debug_section}{mismatch_hint}" + _SUCCESS_TAIL
        )

    def failure_observation(self, exit_code: Any, observation: str) -> str:
        if self.variant != "React" and "AssertionError" in observation:
            return (
                "Observation: An assertion failed.\n"
                f"Error output:\n{observation}\n\n"
                "Read the assertion message carefully. Determine whether "
                "the **CAD code** produced wrong geometry or the **assertion "
                "expectation** was incorrect, and fix whichever is at fault. "
                "Provide the full corrected ```python``` code block."
            )
        return (
            f"Observation: Execution failed (exit_code={exit_code}).\n"
            f"Error output:\n{observation}\n\n"
            "Diagnose the issue in your Thought, then provide a corrected "
            "```python``` code block as your Action."
        )

    # --------------------------------------------------------------------- loop

    def generate(self, prompt: str, output_dir: Path) -> GenerationResult:
        start_time = time.time()
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        output_file = output_dir / OUTPUT_STL_FILENAME
        trace_file = output_dir / TRACE_FILENAME
        (output_dir / PROMPT_FILENAME).write_text(prompt, encoding="utf-8")

        conversation = self.build_messages(prompt)
        attempts: list[dict[str, Any]] = []
        last_error: str | None = None
        last_successful_code: str | None = None

        def finish(success: bool, action: str | None, steps: int, error: str | None):
            trace: dict[str, Any] = {
                "model_name": self.model,
                "provider": self.provider,
                "variant": self.variant,
                "attempts": attempts,
            }
            if success:
                trace.update({"action": action, "steps_used": steps})
            else:
                trace["last_error"] = error
            self._save_trace(trace_file, trace)
            return GenerationResult(
                success=success,
                error=None if success else error,
                generation_time=time.time() - start_time,
                metadata={"action": action, "steps_used": steps},
            )

        try:
            for step in range(1, self.max_iterations + 1):
                response = self.client.invoke(conversation)
                content = response.content if hasattr(response, "content") else str(response)
                conversation.append(("assistant", content))

                action, code = self._parse_react_response(content)
                attempt: dict[str, Any] = {"step": step, "action": action, "raw_response": content}

                if action == "terminate":
                    attempts.append(attempt)
                    if last_successful_code and output_file.exists():
                        return finish(True, "terminate", step, None)
                    return finish(
                        False, "terminate", step,
                        "Agent terminated but no successful STL was produced.",
                    )

                if code is None:
                    last_error = "Model response did not contain a code block."
                    attempt["error"] = last_error
                    attempts.append(attempt)
                    conversation.append((
                        "user",
                        "Observation: Your response did not contain a ```python``` code block.\n"
                        "Reply with a Thought followed by your Action (a ```python``` code block), "
                        "or `Thought: TERMINATE` to accept the last successful result.",
                    ))
                    continue

                execution_code = self._prepare_execution_code(codestring_refine(code), output_file)
                (output_dir / f"react_attempt_{step}.py").write_text(execution_code)

                execution_result = run_process(execution_code, timeout=self.timeout)
                attempt["execution"] = execution_result
                attempts.append(attempt)

                if execution_result.get("exit_code", 1) == 0 and output_file.exists():
                    last_successful_code = execution_code
                    (output_dir / OUTPUT_PYTHON_FILENAME).write_text(execution_code)
                    conversation.append(
                        ("user", self.success_observation(execution_result.get("output", "")))
                    )
                else:
                    observation = execution_result.get("output", "") or "No output returned."
                    observation = self._truncate(observation)
                    last_error = (
                        f"exit_code={execution_result.get('exit_code')}, "
                        f"observation={observation}"
                    )
                    conversation.append((
                        "user",
                        self.failure_observation(execution_result.get("exit_code"), observation),
                    ))
        except Exception as e:  # API error: recorded, the run goes on
            return finish(False, None, len(attempts), f"{type(e).__name__}: {e}")

        if last_successful_code and output_file.exists():
            return finish(True, "max_iterations_reached", self.max_iterations, None)
        return finish(False, None, self.max_iterations, last_error or "ReAct loop ended without success.")

    # ------------------------------------------------------------------ helpers

    @staticmethod
    def _save_trace(trace_file: Path, data: dict[str, Any]) -> None:
        try:
            trace_file.write_text(json.dumps(data, indent=2), encoding="utf-8")
        except Exception:
            pass

    @staticmethod
    def _parse_react_response(text: str) -> tuple[str | None, str | None]:
        """("code", code) if the reply has a ```python``` block, ("terminate", None)
        if it says ``Thought: TERMINATE``, otherwise (None, None)."""
        code_blocks = re.findall(r"```python\s*(.*?)```", text, flags=re.DOTALL)
        code = code_blocks[-1].strip() if code_blocks else None
        if code:
            return "code", code
        if re.search(r"Thought:\s*TERMINATE", text, flags=re.IGNORECASE):
            return "terminate", None
        return None, None

    @staticmethod
    def _prepare_execution_code(code: str, output_file: Path) -> str:
        """Keep code that already has ``create_cad`` and an export (only pointing
        the export at ``output_file``); otherwise wrap it in the template."""
        templated = "def create_cad" in code and "cq.exporters.export" in code
        normalized = code.replace('"prediction.stl"', f'"{output_file}"')
        normalized = normalized.replace("'prediction.stl'", f"'{output_file}'")
        if templated:
            return normalized

        cleaned_lines = [
            line
            for line in normalized.splitlines()
            if not ("exporters.export" in line and ".stl" in line)
        ]
        body = "\n".join(cleaned_lines).strip()
        if "final_result" not in body:
            body += (
                "\nfinal_result = locals().get('result') or locals().get('model') "
                "or locals().get('shape') or locals().get('part')\n"
                "if final_result is None:\n"
                "    final_result = cq.Workplane('XY')\n"
            )
        indented_body = "\n".join(
            ("    " + line if line.strip() else "    ") for line in body.splitlines()
        )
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

    def _truncate(self, text: str) -> str:
        limit = self.observation_limit
        return text if len(text) <= limit else text[:limit] + "\n...[truncated]..."

    def describe(self) -> dict[str, Any]:
        return {
            "method": self.variant,
            "provider": self.provider,
            "model": self.model,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "timeout": self.timeout,
            "max_iterations": self.max_iterations,
        }
