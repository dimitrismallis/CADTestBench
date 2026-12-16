"""``cadtestbench mutate``: write mutations of a reference CadQuery program.

Same procedure as the paper (stage 1 of building the CADTests): the LLM gets
the design prompt and the reference code and returns 5-15 mutated programs,
each breaking a requirement of the prompt. Every mutation is run; those that
crash go back to the LLM to be fixed. The kept mutations
are marked ``human_eval: true`` for review: set it to ``false`` on a mutation
that does not really break the prompt, and later stages ignore it.

Per sample, under ``generated_models/<sample_id>/``::

    prompt.txt, reference_code.py, ground_truth.stl     # the input, and its shape
    generation.json                                     # outcome, tokens
    mutations/generated_mutations.json                  # the kept mutations
    mutations/mutation_stls/mutation_<id>.stl
    mutations/mutation_codes/mutation_<id>_only.py      # each mutation as a script
    mutations/mutation_validation_history.json
    mutations/mutation_conversation_history.json
    mutations/mutations_metadata.json

The prompts below are the paper's, word for word.
"""
from __future__ import annotations

import json
import re
import threading
import time
from pathlib import Path
from typing import Any

from cadtestbench.generation.execution import run_process
from cadtestbench.generation.llm import APIError, FatalAPIError, get_model, invoke
from cadtestbench.generation.runner import GenerationResult, Interrupted

from .sources import Sample, check_reference

#: Fields every mutation must have.
REQUIRED_FIELDS = (
    "mutation_id",
    "mutation_description",
    "prompt_requirement_connection",
    "modified_code",
)

MUTATION_GENERATION_PROMPT = """You are an expert at generating test cases for CAD code by creating intentional mutations.

==============================================================================
TASK
==============================================================================
Given:
- A natural language CAD design prompt, and
- A reference CADQuery implementation that satisfies this prompt,

produce 5-15 mutation variants of the code. These variants must intentionally break one or more geometric requirements from the design prompt.

Very important:
- Only the natural language prompt defines requirements.
- The reference code does NOT add any requirements. Code parameters, literal values, or implementation choices that are not mentioned in the prompt are NOT requirements.
- Mutations that only change unconstrained implementation details or numbers that the prompt does not specify are NOT valid and must NOT be generated.
- Avoid generating mutations that are too similar to each other. Each mutation must break a different requirement or break the same requirement in a different way.
- Do NOT generate mutations that change the plane orientation, position, or scale of the entire model unless the prompt specifically requires it.
- Do NOT use CAD conventions or common sense to infer requirements that are not explicitly stated in the prompt.
The following are NOT valid mutations:
- Changing extrusion direction when the prompt does not specify direction
- Changing sign of a dimension when magnitude is not specified
- Violations based on "default behavior", "expected orientation", or "typical modeling conventions" when the prompt does not specify these aspects.

Each mutation should:
1. Be syntactically valid Python and valid CADQuery code that executes without runtime errors.
2. Modify only the modeling operations that affect the final geometry.
3. Intentionally break one or more requirements from the design prompt.
4. Produce final geometry that violates the prompt in some way, so that a purely geometry based evaluation would mark it as incorrect.

Do not introduce changes that affect only comments, variable names, logging, or other non geometric behavior.

==============================================================================
OUTPUT FORMAT
==============================================================================
Return a JSON array with mutation objects. Each object must have:

```json
[
  {
    "mutation_id": 1,
    "mutation_description": "Complete geometric failure description with all details needed to write an assertion",
    "modified_code": "Complete working CADQuery code for this mutation",
  },
  ...
]
```
**Field Requirements:**
1. **mutation_id** (integer): Unique sequential identifier
2. **mutation_description** (string): A detailed explanation of the generated mutation.
This description must include:
   - Which requirement from the prompt is violated. Only the prompt defines requirements. Changing something in the reference code is not a violation unless that change contradicts the prompt text.
   - The geometric effect of this change.
   - How the resulting geometry differs from the correct one.
   - It must refer ONLY to requirements that exist in the prompt text or that are semantically implied by it (for example "cube" means equal edges).
3. **prompt_requirement_connection** (string): A  statement showing precisely how the mutation breaks a specific requirement from the prompt.
   - It must have the form: "The prompt requires X, but the mutated geometry has Y."
4. **modified_code** (string): The complete mutated CADQuery code
   - Must be syntactically valid and executable
   - Should follow the same structure as the reference code
"""


def format_mutation_generation_request(prompt: str, reference_code: str) -> str:
    """Format request for generating requirement-breaking mutations."""
    return f"""**User Prompt:**
{prompt}

**Reference CADQuery Code:**
```python
{reference_code}
```

Generate 5-30 code mutations that intentionally violate different requirements from the **User Prompt**."""


MUTATION_FIX_OBSERVATION = """Some of the mutations didnt executed correctly.

Invalid mutations with errors:
```json
{invalid_mutations_json}
```

**ACTION REQUIRED:**
Fix the invalid mutations above so they execute without errors. Maintain each mutation's intent (what requirement it breaks) but fix the execution errors.

First provide your analysis addressing the issues, then return the fixed mutations as a JSON array in a ```json code block."""


def format_mutation_fix_observation(
    iteration: int,
    valid_mutations: list,
    invalid_mutations: list
) -> str:
    """Format REACT-style observation for mutation validation iteration."""
    import json

    valid_ids = [m["mutation_id"] for m in valid_mutations]

    return MUTATION_FIX_OBSERVATION.format(
        iteration=iteration,
        valid_count=len(valid_mutations),
        valid_ids=valid_ids,
        invalid_count=len(invalid_mutations),
        invalid_mutations_json=json.dumps(invalid_mutations, indent=2)
    )


class MutationGenerator:
    """One LLM call for the mutations, then up to ``max_fix_iterations`` rounds of
    running them and sending the crashing ones back to be fixed.

    The first call uses the provider's default temperature and the fix calls
    ``fix_temperature``, as in the paper.
    """

    name = "mutations"

    def __init__(
        self,
        provider: str,
        model: str,
        api_key: str | None = None,
        max_tokens: int | None = None,
        timeout: float = 300,
        max_fix_iterations: int = 3,
        fix_temperature: float = 0.7,
    ):
        self.provider = provider
        self.model = model
        self.max_tokens = max_tokens
        self.timeout = timeout
        self.max_fix_iterations = max_fix_iterations
        self.fix_temperature = fix_temperature
        kwargs: dict[str, Any] = {"api_key": api_key}
        # Unset: the model's own maximum reply length.
        if max_tokens is not None:
            kwargs["max_tokens"] = max_tokens
        self.client = get_model(provider, model, **kwargs)
        self.fix_client = get_model(provider, model, temperature=fix_temperature, **kwargs)

    def describe(self) -> dict[str, Any]:
        return {
            "method": self.name,
            "provider": self.provider,
            "model": self.model,
            "max_tokens": self.max_tokens or getattr(self.client, "max_tokens", None),
            "timeout": self.timeout,
            "max_fix_iterations": self.max_fix_iterations,
            "fix_temperature": self.fix_temperature,
        }

    def generate(
        self, sample: Sample, output_dir: Path, stop: threading.Event | None = None
    ) -> GenerationResult:
        start_time = time.time()
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        (output_dir / "prompt.txt").write_text(sample.prompt, encoding="utf-8")
        (output_dir / "reference_code.py").write_text(sample.code, encoding="utf-8")

        problem = check_reference(sample.code, output_dir / "ground_truth.stl", self.timeout)
        if problem:
            return GenerationResult(
                success=False,
                error=f"Reference code rejected: {problem}",
                generation_time=time.time() - start_time,
                metadata={"llm_calls": []},
            )
        _check_stop(stop)

        calls: list[dict[str, Any]] = []
        try:
            outcome = self._mutate(sample, output_dir / "mutations", calls, stop)
        except (APIError, FatalAPIError, Interrupted):
            raise
        except Exception as e:  # a reply that could not be used
            outcome = {"success": False, "error": f"{type(e).__name__}: {e}"}
        return GenerationResult(
            success=outcome["success"],
            error=outcome.get("error"),
            generation_time=time.time() - start_time,
            metadata={"llm_calls": calls, **outcome.get("metadata", {})},
        )

    def _mutate(
        self,
        sample: Sample,
        output_dir: Path,
        calls: list[dict[str, Any]],
        stop: threading.Event | None,
    ) -> dict[str, Any]:
        """Ask for mutations, run and fix them, and write the kept ones."""
        start_time = time.time()
        output_dir.mkdir(parents=True, exist_ok=True)

        messages = [
            {"role": "system", "content": MUTATION_GENERATION_PROMPT},
            {"role": "user", "content": format_mutation_generation_request(sample.prompt, sample.code)},
        ]
        response, info = invoke(self.client, messages)
        calls.append(info)
        _check_stop(stop)
        content = response.content
        messages.append({"role": "assistant", "content": content})
        try:
            mutations = _parse_mutations(content)
        except (json.JSONDecodeError, ValueError) as e:
            (output_dir / "mutation_generation_error.txt").write_text(
                f"Error: {e}\n\nRaw Response:\n{content}", encoding="utf-8"
            )
            return {"success": False, "error": f"Failed to parse mutations JSON: {e}"}

        kept, history = self._validate_and_fix(mutations, messages, output_dir, calls, stop)
        _save_json(output_dir / "mutation_validation_history.json", history)
        _save_json(output_dir / "mutation_conversation_history.json", messages)
        counts = {"mutations": len(kept), "validation_rounds": len(history)}
        if not kept:
            return {"success": False, "error": "No mutation ran without errors.", "metadata": counts}
        self._write_mutations(output_dir, sample, kept, history, content, start_time)
        return {"success": True, "metadata": counts}

    def _validate_and_fix(
        self,
        mutations: list[dict[str, Any]],
        messages: list[dict[str, str]],
        output_dir: Path,
        calls: list[dict[str, Any]],
        stop: threading.Event | None,
    ) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
        """Run every mutation; send the failing ones back to be fixed, for up to
        ``max_fix_iterations`` rounds. Returns the mutations that ran, and one
        history entry per round. ``messages`` gets the fix exchanges appended."""
        stl_dir = output_dir / "mutation_stls"
        stl_dir.mkdir(parents=True, exist_ok=True)
        kept: list[dict[str, Any]] = []
        history: list[dict[str, Any]] = []

        for iteration in range(self.max_fix_iterations):
            valid, invalid = self._run_mutations(mutations, stl_dir, stop)
            kept.extend(valid)
            history.append({
                "iteration": iteration + 1,
                "valid_count": len(valid),
                "invalid_count": len(invalid),
                "invalid_ids": [m["mutation_id"] for m in invalid],
            })
            if not invalid or iteration == self.max_fix_iterations - 1:
                break

            messages.append({
                "role": "user",
                "content": format_mutation_fix_observation(
                    iteration=iteration + 1, valid_mutations=valid, invalid_mutations=invalid,
                ),
            })
            # An API failure here makes the sample an API error, redone on the next
            # run (the paper's code kept the mutations it had and stopped fixing).
            fix_response, info = invoke(self.fix_client, messages)
            calls.append(info)
            _check_stop(stop)
            fix_content = fix_response.content
            messages.append({"role": "assistant", "content": fix_content})
            try:
                fixed = _parse_json_array(fix_content)
                if not isinstance(fixed, list):
                    fixed = []
                else:
                    for mutation in fixed:
                        mutation.setdefault("human_eval", True)
                history[-1]["fix_attempt"] = {
                    "fixed_count": len(fixed),
                    "fixed_ids": [m["mutation_id"] for m in fixed],
                    "llm_response": fix_content[:500],
                }
            except Exception as e:
                history[-1]["fix_error"] = str(e)
                break
            mutations = fixed
            if not mutations:
                break
        return kept, history

    def _run_mutations(
        self, mutations: list[dict[str, Any]], stl_dir: Path, stop: threading.Event | None
    ) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
        """Run each mutation once. Returns those that ran, and those that failed with their error."""
        valid, invalid = [], []
        for mutation in mutations:
            mutation_id = mutation["mutation_id"]
            code = mutation["modified_code"]
            stl_path = stl_dir / f"mutation_{mutation_id}.stl"
            if "cq.exporters.export" not in code:
                code += (
                    "\n\n# Export to STL for comparison\n"
                    f"cq.exporters.export(final_result, str('{stl_path}'))\n"
                )
            result = run_process(code, timeout=self.timeout)
            _check_stop(stop)
            if result["exit_code"] == 0:
                valid.append(mutation)
            else:
                invalid.append({
                    "mutation_id": mutation_id,
                    "mutation_description": mutation["mutation_description"],
                    "prompt_requirement_connection": mutation.get("prompt_requirement_connection", ""),
                    "modified_code": mutation["modified_code"],
                    "error": str(result["output"])[:1000],
                })
        return valid, invalid

    def _write_mutations(
        self,
        output_dir: Path,
        sample: Sample,
        mutations: list[dict[str, Any]],
        history: list[dict[str, Any]],
        first_reply: str,
        start_time: float,
    ) -> None:
        """generated_mutations.json, each mutation as a script, and mutations_metadata.json."""
        for mutation in mutations:
            mutation.setdefault("human_eval", True)
        _save_json(output_dir / "generated_mutations.json", mutations)

        code_dir = output_dir / "mutation_codes"
        code_dir.mkdir(exist_ok=True)
        for mutation in mutations:
            mutation_id = mutation["mutation_id"]
            code = mutation["modified_code"]
            if "cq.exporters.export" not in code:
                # Relative, so the script runs from its own folder on any machine.
                code += f"\n\n# Export to STL\ncq.exporters.export(final_result, 'mutation_{mutation_id}.stl')\n"
            (code_dir / f"mutation_{mutation_id}_only.py").write_text(code, encoding="utf-8")

        _save_json(output_dir / "mutations_metadata.json", {
            "prompt": sample.prompt,
            "reference_code": sample.code,
            "generation_time": time.time() - start_time,
            "model": self.model,
            "temperature": self.fix_temperature,
            "valid_mutation_count": len(mutations),
            "validation_iterations": len(history),
            "validation_history_summary": [
                {"iteration": h["iteration"], "valid": h["valid_count"], "invalid": h["invalid_count"]}
                for h in history
            ],
            "llm_raw_response": first_reply,
        })


def _parse_mutations(content: str) -> list[dict[str, Any]]:
    """The mutations of the first reply: a JSON array whose items have every :data:`REQUIRED_FIELDS`."""
    mutations = _parse_json_array(content)
    if not isinstance(mutations, list):
        raise ValueError("Mutations must be a JSON array")
    for mutation in mutations:
        missing_fields = [f for f in REQUIRED_FIELDS if f not in mutation]
        if missing_fields:
            raise ValueError(
                f"Mutation {mutation.get('mutation_id', '?')} missing fields: {missing_fields}"
            )
        mutation.setdefault("human_eval", True)
    return mutations


def _parse_json_array(content: str) -> Any:
    """The reply's ```json block, else its first [...] array, else the whole reply."""
    match = re.search(r"```json\s*(.*?)\s*```", content, re.DOTALL)
    if match:
        return json.loads(match.group(1))
    match = re.search(r"\[\s*\{.*?\}\s*\]", content, re.DOTALL)
    return json.loads(match.group(0) if match else content)


def _check_stop(stop: threading.Event | None) -> None:
    if stop is not None and stop.is_set():
        raise Interrupted


def _save_json(path: Path, data: Any) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
