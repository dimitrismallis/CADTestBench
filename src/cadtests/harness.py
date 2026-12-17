"""Running tests on a model, as the paper's test generator did.

Each test is wrapped in a ``try`` block after the model's code, with a
``check(condition, pass_msg, fail_msg)`` helper, and prints one marker line::

    ✓ [Assertion 3] PASSED: <pass_msg>
    ✗ [Assertion 3] FAILED: <fail_msg>
    ✗ [Assertion 3] ERROR (KeyError): <message>

The results are read back from those lines. Augmentations rotate, move and
(optionally) scale the model before the tests run; a test of a requirement
should not depend on where the part sits.

This is the code used for the paper, unchanged apart from layout.
"""
from __future__ import annotations

import itertools
import json
import math
import random
import re
from typing import Any


def parse_assertions_json(content: str) -> list[dict[str, Any]]:
    """
    Parse JSON assertions from LLM response.
    Handles markdown code blocks if present.
    """
    json_content = content.strip()

    if json_content.startswith("```"):
        lines = json_content.split("\n")
        json_content = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])
        if json_content.startswith("json"):
            json_content = json_content[4:].strip()
    elif "```" in json_content:
        # Handle model replies that include prose before/after a fenced JSON block.
        match = re.search(r"```(?:json)?\s*(.*?)```", json_content, flags=re.IGNORECASE | re.DOTALL)
        if match:
            json_content = match.group(1).strip()

    if not json_content.startswith("["):
        # Fallback: extract the first apparent JSON array span.
        start = json_content.find("[")
        end = json_content.rfind("]")
        if start != -1 and end != -1 and end > start:
            json_content = json_content[start:end + 1].strip()

    assertions_list = json.loads(json_content)

    if not isinstance(assertions_list, list):
        raise ValueError("Response must be a JSON array")

    return assertions_list


def ensure_assertion_ids(assertions_list: list[dict[str, Any]]) -> None:
    """
    Ensure all assertions have an assertion_id field.
    Modifies the list in-place.
    """
    for i, assertion in enumerate(assertions_list):
        if "assertion_id" not in assertion or assertion["assertion_id"] is None:
            assertion["assertion_id"] = i + 1


def filter_passed_assertions(
    assertions_list: list[dict[str, Any]],
    failed_ids: set
) -> list[dict[str, Any]]:
    """
    Filter assertions to only include those that passed.
    """
    return [a for a in assertions_list if a.get("assertion_id") not in failed_ids]


def build_assertions_code(assertions_list: list[dict[str, Any]]) -> str:
    """
    Build executable Python code from the assertions list.
    All assertions will run even if some fail, with results collected.
    """
    if not assertions_list:
        return "\n# No assertions generated\n"

    assertions_code = "\n# Generated Assertions\n"
    assertions_code += "print('\\n=== Running Assertions ===')\n"
    assertions_code += "assertion_results_tracker = {'passed': [], 'failed': []}\n\n"
    assertions_code += "_check_pass_msg = None\n"
    assertions_code += "def check(condition, pass_msg, fail_msg):\n"
    assertions_code += "    global _check_pass_msg\n"
    assertions_code += "    if not condition:\n"
    assertions_code += "        raise AssertionError(fail_msg)\n"
    assertions_code += "    _check_pass_msg = pass_msg\n\n"

    for assertion in assertions_list:
        assertion_code = assertion.get("assertion_code", "")
        assertion_desc = assertion.get("assertion_description", "Unknown assertion")
        assertion_id = assertion.get("assertion_id", -1)
        if not assertion_code:
            continue

        assertion_desc_safe = assertion_desc.replace("'", "\\'").replace('"', '\\"')

        assertions_code += f"# Assertion {assertion_id}: {assertion_desc}\n"
        assertions_code += "_check_pass_msg = None\n"
        assertions_code += "try:\n"

        code_lines = assertion_code.replace("\\n", "\n").split("\n")
        non_empty_lines = [line for line in code_lines if line.strip()]
        if non_empty_lines:
            min_indent = min(len(line) - len(line.lstrip()) for line in non_empty_lines)
        else:
            min_indent = 0

        for line in code_lines:
            if line.strip():
                relative_indent = len(line) - len(line.lstrip()) - min_indent
                dedented_line = line.lstrip()
                assertions_code += f"    {' ' * relative_indent}{dedented_line}\n"

        assertions_code += "    _msg = _check_pass_msg or 'OK'\n"
        assertions_code += f"    print(f'\\u2713 [Assertion {assertion_id}] PASSED: {{_msg}}')\n"
        assertions_code += f"    assertion_results_tracker['passed'].append({assertion_id})\n"
        assertions_code += "except AssertionError as e:\n"
        assertions_code += f"    print(f'\\u2717 [Assertion {assertion_id}] FAILED: {{e}}')\n"
        assertions_code += (
            "    assertion_results_tracker['failed'].append({"
            f"'id': {assertion_id}, 'description': '{assertion_desc_safe}', 'error': str(e)}})\n"
        )
        assertions_code += "except Exception as e:\n"
        assertions_code += f"    print(f'\u2717 [Assertion {assertion_id}] ERROR ({{type(e).__name__}}): {{e}}')\n"
        assertions_code += (
            "    assertion_results_tracker['failed'].append({"
            f"'id': {assertion_id}, 'description': '{assertion_desc_safe}', "
            "'error': f'{type(e).__name__}: {e}'})\n"
        )
        assertions_code += "\n"

    return assertions_code


def split_assertion_failure_ids(execution_output: str) -> dict[str, list[int]]:
    """
    Split assertion failures into FAILED vs ERROR IDs based on execution output.
    """
    failed_ids: list[int] = []
    error_ids: list[int] = []

    for line in execution_output.splitlines():
        match = re.search(r"✗ \[Assertion (\d+)\] (FAILED|ERROR)", line)
        if not match:
            continue
        assertion_id = int(match.group(1))
        status = match.group(2)
        if status == "FAILED":
            failed_ids.append(assertion_id)
        elif status == "ERROR":
            error_ids.append(assertion_id)

    return {"failed": failed_ids, "errors": error_ids}


def parse_assertion_results(
    execution_result: dict[str, Any],
    assertions_list: list[dict[str, Any]]
) -> dict[str, Any]:
    """
    Parse assertion execution results from output.
    """
    assertion_results = {
        "exit_code": execution_result["exit_code"],
        "output": execution_result["output"],
        "success": execution_result["exit_code"] == 0,
        "total_assertions": len(assertions_list),
        "passed_assertions": 0,
        "failed_assertions": 0,
        "failed_assertion_ids": []
    }

    output_lines = execution_result["output"].split("\n")
    for line in output_lines:
        m_pass = re.search(r"✓ \[Assertion (\d+)\] PASSED", line)
        if m_pass:
            assertion_results["passed_assertions"] += 1
            continue
        m_fail = re.search(r"✗ \[Assertion (\d+)\] (FAILED|ERROR)", line)
        if m_fail:
            assertion_results["failed_assertions"] += 1
            assertion_results["failed_assertion_ids"].append(int(m_fail.group(1)))

    return assertion_results


_AUGMENTATION_AXES = [
    ((1, 0, 0), "X"),
    ((0, 1, 0), "Y"),
    ((0, 0, 1), "Z"),
]
_AUGMENTATION_ANGLES = [90, 270]


def generate_augmentations(
    num_samples: int = 10,
    seed: int = 42,
    translation_range: tuple[float, float] = (-10.0, 10.0),
    scale: bool = False,
    scale_range: tuple[float, float] = (0.1, 100.0),
) -> list[dict[str, Any]]:
    rng = random.Random(seed)
    rotation_options = [
        (axis, name, angle)
        for (axis, name), angle in itertools.product(
            _AUGMENTATION_AXES, _AUGMENTATION_ANGLES
        )
    ]
    log_lo = math.log(scale_range[0])
    log_hi = math.log(scale_range[1])
    augmentations = []
    for i in range(num_samples):
        axis, axis_name, angle = rng.choice(rotation_options)
        lo, hi = translation_range
        tx = round(rng.uniform(lo, hi), 3)
        ty = round(rng.uniform(lo, hi), 3)
        tz = round(rng.uniform(lo, hi), 3)
        s = round(math.exp(rng.uniform(log_lo, log_hi)), 4) if scale else 1.0
        augmentations.append({
            "id": i,
            "rotation_axis": axis,
            "rotation_axis_name": axis_name,
            "rotation_angle": angle,
            "translation": (tx, ty, tz),
            "scale": s,
        })
    return augmentations


def build_augmentation_code(augmentation: dict[str, Any]) -> str:
    axis = augmentation["rotation_axis"]
    angle = augmentation["rotation_angle"]
    tx, ty, tz = augmentation["translation"]
    s = augmentation.get("scale", 1.0)
    lines = "\n"
    if s != 1.0:
        # Use gp_Trsf with SetScaleFactor for uniform scaling. This preserves
        # analytical surface types (Plane, Cylinder, etc.) unlike transformGeometry
        # which converts everything to BSpline via gp_GTrsf.
        lines += (
            f"from OCP.gp import gp_Trsf as _gp_Trsf\n"
            f"from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform as _BRepTransform\n"
            f"_trsf = _gp_Trsf()\n"
            f"_trsf.SetScaleFactor({s})\n"
            f"_scaled = _BRepTransform(final_result.val().wrapped, _trsf, True).Shape()\n"
            f"final_result = cq.Workplane().newObject([cq.Shape.cast(_scaled)])\n"
        )
    lines += (
        f"final_result = final_result.rotate((0,0,0), {axis}, {angle})"
        f".translate(({tx}, {ty}, {tz}))\n"
    )
    return lines


def count_mutation_aug_not_caught(
    mutation_results: dict[str, Any] | None,
) -> int:
    if not mutation_results:
        return 0
    count = 0
    for md in mutation_results.get("mutation_details", []):
        for ar in md.get("augmentation_results", []):
            aug_output = ar["execution_result"].get("output", "")
            aug_failed = aug_output.count("\u2717 [Assertion") - aug_output.count("ERROR")
            aug_errors = aug_output.count("ERROR")
            if aug_failed <= 0 and aug_errors <= 0:
                count += 1
    return count


def apply_assertion_refinements(
    current_assertions: list[dict[str, Any]],
    refinement_updates: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    current_by_id = {a.get("assertion_id"): a for a in current_assertions if a.get("assertion_id") is not None}
    refined_assertions: list[dict[str, Any]] = []
    processed_ids = set()

    for update in refinement_updates:
        if not isinstance(update, dict):
            continue
        assertion_id = update.get("assertion_id")
        status = update.get("status")
        if assertion_id is None:
            continue

        if status == "unchanged":
            if assertion_id in current_by_id:
                refined_assertions.append(current_by_id[assertion_id])
                processed_ids.add(assertion_id)
        elif status == "updated":
            if all(k in update for k in ("assertion_description", "prompt_justification", "assertion_code")):
                refined_assertions.append({
                    "assertion_id": assertion_id,
                    "assertion_description": update["assertion_description"],
                    "prompt_justification": update["prompt_justification"],
                    "assertion_code": update["assertion_code"],
                })
                processed_ids.add(assertion_id)
        elif status == "new":
            if all(k in update for k in ("assertion_description", "prompt_justification", "assertion_code")):
                refined_assertions.append({
                    "assertion_id": assertion_id,
                    "assertion_description": update["assertion_description"],
                    "prompt_justification": update["prompt_justification"],
                    "assertion_code": update["assertion_code"],
                })
        elif status == "deleted":
            processed_ids.add(assertion_id)

    for assertion in current_assertions:
        assertion_id = assertion.get("assertion_id")
        if assertion_id not in processed_ids:
            refined_assertions.append(assertion)

    refined_assertions.sort(key=lambda a: a.get("assertion_id", 0))
    return refined_assertions
