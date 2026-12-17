"""The paper's prompts for writing CADTests, word for word.

The system prompt is ``system_prompt.md``. The first request is
:func:`format_user_generation_request`; the first refinement round also sends
:data:`UNIFIED_REFINEMENT_PROMPT`, and each round sends
:func:`format_unified_refinement_request` with the results on the reference
and on the mutations.

Keep the text unchanged: the released tests were generated with it.
"""
from __future__ import annotations

from functools import cache
from importlib.resources import files


@cache
def system_prompt() -> str:
    """The system prompt, with surrounding whitespace stripped."""
    return files("cadtests").joinpath("system_prompt.md").read_text(encoding="utf-8").strip()


def format_user_generation_request(prompt: str) -> str:
    """Format the initial user request for assertion generation."""
    return f"Generate assertions for the user request: {prompt}"


UNIFIED_REFINEMENT_PROMPT = """Your task now is to refine CAD test assertions using dual feedback: execution failures on ground truth AND mutation testing results.

==============================================================================
TASK: Add or Update Assertions
==============================================================================
Assertions were tested against:
1. **Ground Truth Code**: The correct implementation
2. **Mutations**: Code variants that intentionally violate requirements

**IMPORTANT**: 
- Mutations are tested exclusively with assertions that pass on ground truth.
- Any assertion failing on ground truth is buggy and automatically excluded from mutation testing.
- If an assertion passes on ground truth but errors on a mutation, the mutation IS caught (the mutation broke the assertion).
- A mutation is "caught" if ANY assertion fails OR errors on it (since all assertions pass on ground truth).

These evaluations reveal two distinct classes of issues:

1. Failed Assertions on Ground Truth
  - These are assertions that flag an error on valid, correct geometry.
  - This indicates the assertion itself is flawed.

  Your job for these cases:
    - Diagnose the specific technical and conceptual problem
    - Revise the assertion without contradicting the prompt

2. Uncaught Mutations
  - These are mutation variants that pass all assertions.
  - This MAY mean the test suite is incomplete, OR the mutation doesn't violate actual prompt requirements.
  
  Common causes:
    - Assertion is too weak or too narrow
    - Mutation changed geometry in a way not covered by current checks
    - Assertion checks the wrong metric or attribute
    - Assertion relies on superficial properties that remain unchanged under mutation
    - Mutation affects higher level semantics (for example symmetry, connectivity) that were never asserted
    - **OR: The mutation doesn't actually violate any requirement from the prompt** (false positive)
  
  Your job for these cases:
    - **First**: Determine if the mutation actually violates a requirement stated in the prompt
    - **If YES**: Propose new assertions or modify existing ones to catch it
    - **If NO**: The mutation is acceptable - mark relevant assertions as "unchanged" and ignore this mutation
    - Only add assertions for prompt requirements that are explicitly stated or strongly implied
    - Do NOT add assertions for variations that don't contradict the prompt text

==============================================================================
INPUT INFORMATION
==============================================================================
You will receive:
1. **Original User Prompt**: The CAD design requirements
2. **Current Assertions**: Existing test assertions
3. **Ground Truth Execution**: Which assertions failed on correct code
4. **Mutation Testing**: Which mutations weren't caught

==============================================================================
OUTPUT FORMAT
==============================================================================
First, provide analysis explaining:
- Why each ground truth assertion failed (if any)
- Why each mutation wasn't caught (if any)
- Your refinement strategy for both issues

Then output JSON array with all assertions (updated, new, or unchanged).

**JSON Structure:**

For UNCHANGED assertions:
```json
{
  "assertion_id": <int>,
  "status": "unchanged"
}
```

For UPDATED assertions:
```json
{
  "assertion_id": <int>,
  "status": "updated",
  "assertion_description": <string>,
  "prompt_justification": <string>,
  "assertion_code": <string>,
  "update_reason": "Why this was updated (ground truth failure or mutation gap)"
}
```

For NEW assertions:
```json
{
  "assertion_id": <int>,
  "status": "new",
  "assertion_description": <string>,
  "prompt_justification": <string>,
  "assertion_code": <string>,
  "targets_mutation": <int or list of ints>,  // Which mutation(s) this should catch
  "reason": "Addresses uncaught mutation(s)"
}
```

**Requirements:**
- Include ALL assertions (even unchanged ones)
- For new assertions, use sequential IDs starting after highest existing ID
- For assertions failing on ground truth try to update them
- Updated assertions can address either ground truth failures or mutation gaps
"""


def _format_augmentation_desc(aug: dict) -> str:
    """Format a single augmentation as a human-readable short string."""
    scale = aug.get("scale", 1.0)
    scale_str = f", scale {scale}" if scale != 1.0 else ""
    return (
        f"rot {aug['rotation_angle']}\u00b0 {aug['rotation_axis_name']}, "
        f"trans {aug['translation']}{scale_str}"
    )


_ASSERTION_LINE_RE = r'[✗✓]\s*\[Assertion\s+(\d+)\]\s+(PASSED|FAILED|ERROR)(?:\s*\([^)]*\))?:\s*(.*)'


def _parse_per_assertion_errors(output: str) -> dict:
    """Extract per-assertion error messages from execution output.

    Returns {assertion_id: error_message_string} for failed/errored assertions.
    Handles the single-line format: ✗ [Assertion N] FAILED: message
    """
    import re
    errors: dict = {}
    for line in output.splitlines():
        m = re.match(_ASSERTION_LINE_RE, line)
        if m and m.group(2) in ("FAILED", "ERROR"):
            errors[int(m.group(1))] = m.group(3).strip()
    return errors


def _parse_passed_assertion_lines(output: str) -> list:
    """Extract full '✓ [Assertion N] PASSED: message' lines from execution output."""
    import re
    lines: list = []
    for line in output.splitlines():
        m = re.match(_ASSERTION_LINE_RE, line)
        if m and m.group(2) == "PASSED":
            lines.append(line.strip())
    return lines


def format_unified_refinement_request(
    prompt: str,
    current_assertions: list,
    ground_truth_failures: dict,
    uncaught_mutations: list,
    caught_mutations: list,
    mutation_summary: dict,
    gt_augmentation_results: list | None = None,
) -> str:
    """Format request for unified refinement based on both ground truth and mutations."""
    import json

    import re

    assertion_ids = [a.get("assertion_id") for a in current_assertions]
    execution_output = ground_truth_failures.get("output", "")

    # ---- Section 1: Ground Truth assertion failures (base + augmentations) ----
    # Treat base and augmentations uniformly — only report failures.

    assertion_desc_map = {a.get("assertion_id"): a.get("assertion_description", "") for a in current_assertions}

    # Parse base errors
    base_errors = _parse_per_assertion_errors(execution_output)

    # Parse augmentation errors
    aug_failures: dict = {aid: [] for aid in assertion_ids}
    num_augs = len(gt_augmentation_results) if gt_augmentation_results else 0
    if gt_augmentation_results:
        for ar in gt_augmentation_results:
            desc = _format_augmentation_desc(ar["augmentation"])
            failed_ids = set(ar["assertion_results"].get("failed_assertion_ids", []))
            if not failed_ids:
                continue
            aug_output = ar.get("execution_result", {}).get("output", "")
            aug_errors = _parse_per_assertion_errors(aug_output)
            for aid in failed_ids:
                if aid in aug_failures:
                    aug_failures[aid].append({
                        "desc": desc,
                        "error": aug_errors.get(aid, ""),
                    })

    # Build output: only assertions that failed in at least one run
    unified_lines: list = []
    for aid in assertion_ids:
        base_err = base_errors.get(aid)
        afails = aug_failures.get(aid, [])
        if base_err is None and not afails:
            continue
        desc = assertion_desc_map.get(aid, "")
        unified_lines.append(f"Assertion {aid} FAILED — \"{desc}\"")
        if base_err is not None:
            unified_lines.append(f"  \u2717 base: {base_err}")
        for af in afails:
            err_suffix = af["error"] if af["error"] else "unknown error"
            unified_lines.append(f"  \u2717 {af['desc']}: {err_suffix}")

    aug_note = ""
    if num_augs > 0:
        aug_note = (
            f"The ground truth was tested on base and {num_augs} affine "
            "transforms (90\u00b0 axis rotations + random translations). "
        )

    if unified_lines:
        gt_section = f"**Ground Truth Assertion Failures:**\n{aug_note}```\n{chr(10).join(unified_lines)}\n```\n"
    else:
        gt_section = "**Ground Truth Results:** All assertions passed on base and all augmentations.\n"

    # ---- Section 2: Uncaught mutations only (base + augmentation uniform) ----
    all_mutations = uncaught_mutations + caught_mutations
    all_mutations.sort(key=lambda m: m.get("mutation_id", 0))

    # Collect every (mutation, run) pair that escaped detection
    uncaught_blocks: list = []
    uncaught_mutation_ids: set = set()
    for m in all_mutations:
        mid = m.get("mutation_id")
        desc = m.get("mutation_description", "")
        prc = m.get("prompt_requirement_connection", "")
        aug_results = m.get("augmentation_results", [])

        not_caught_runs: list = []
        if not m.get("was_caught"):
            not_caught_runs.append((None, m.get("execution_output", "")))
        for ar in aug_results:
            if ar.get("crashed", False):
                continue
            if ar["assertion_results"].get("failed_assertions", 0) == 0:
                aug_label = _format_augmentation_desc(ar["augmentation"])
                aug_output = ar.get("execution_result", {}).get("output", "")
                not_caught_runs.append((aug_label, aug_output))

        if not not_caught_runs:
            continue

        uncaught_mutation_ids.add(mid)
        for run_label, run_output in not_caught_runs:
            passed_lines = _parse_passed_assertion_lines(run_output)
            header = f"Mutation {mid}" if run_label is None else f"Mutation {mid} — {run_label}"
            block_lines = [
                f"{header}: NOT CAUGHT",
                f"  Description: {desc}",
                f"  Prompt requirement: {prc}",
            ]
            if passed_lines:
                block_lines.append("  Passed assertions:")
                for pl in passed_lines:
                    block_lines.append(f"    {pl}")
            uncaught_blocks.append("\n".join(block_lines))

    mutation_section = ""
    if uncaught_blocks:
        total = len(all_mutations)
        summary = "The following mutations were not caught:\n\n"
        mutation_section = f"**Uncaught Mutations:**\n{summary}{(chr(10) * 2).join(uncaught_blocks)}"
    elif all_mutations:
        mutation_section = f"**Mutation Results:** All {len(all_mutations)} mutations were caught."

    return  f"""**Original User Prompt:**
{prompt}

**Current Assertions:**
```json
{json.dumps(current_assertions, indent=2)}
```

{gt_section}{mutation_section}

**YOUR TASK:**
1. Update/fix assertions that failed on ground truth
2. {"Add new assertions or update existing ones to catch the uncaught mutation(s)" if uncaught_mutations else "All mutations are caught - great job!"}
3. Keep assertions that are working correctly

First provide your analysis addressing the issues, then output the complete refined assertion list in a ```json code block."""
