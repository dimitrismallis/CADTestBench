"""``cadtestbench generate_cadtests``: write CADTests for a reference CadQuery program.

The paper's procedure (stage 2 of building CADTests), as the run that produced
the released tests used it:

1. The LLM reads the design prompt (not the code) and writes tests, each a
   few lines ending in ``check(condition, pass_msg, fail_msg)``.
2. The tests run on the reference and on rotated, moved (and, for abstract
   prompts, scaled) copies of it. Tests that fail on the reference are left out.
3. The tests that pass run on each reviewed mutation (``human_eval: true``) and
   its moved copies. A mutation is caught when any test fails or errors on it.
4. Up to 4 refinement rounds: the LLM sees which tests failed on the reference
   and which mutations no test caught, and adds, updates or deletes tests.
   Each round is run again as in steps 2 and 3.
5. The kept tests are those that pass on the reference after the last round.

Without mutations (``mutations_dir=None``, ``--no-mutations``), steps 3 and 4
are skipped: the kept tests are those of step 1 that pass on the reference. This
is what the paper's generator did when it was given no mutations.

Per sample, under ``generated_models/<sample_id>/``::

    prompt.txt, reference_code.py        # the input
    generation.json                      # outcome, counts, tokens
    generated_assertions.json            # the kept tests (paper's field names)
    code_with_assertions_final.py        # the reference with the kept tests, runnable
    conversation.json                    # the LLM conversation, and what each round changed
    results.json                         # each test on the reference and its copies; each mutation, caught by which tests

On failure, ``assertion_generation_error.txt`` (a reply that could not be read)
or ``failed_code_with_assertions_initial.py`` (the script that crashed).

"""
from __future__ import annotations

import json
import re
import tempfile
import threading
import time
from pathlib import Path
from typing import Any

from cadtestbench.generation.execution import run_process
from cadtestbench.generation.llm import get_model, invoke
from cadtestbench.generation.runner import GenerationResult, Interrupted
from cadtestbench.generation.sources import Sample, check_reference

from .harness import (
    apply_assertion_refinements,
    build_assertions_code,
    build_augmentation_code,
    count_mutation_aug_not_caught,
    ensure_assertion_ids,
    filter_passed_assertions,
    generate_augmentations,
    parse_assertion_results,
    parse_assertions_json,
    split_assertion_failure_ids,
)
from .prompts import (
    UNIFIED_REFINEMENT_PROMPT,
    format_unified_refinement_request,
    format_user_generation_request,
    system_prompt,
)

_MARKERS = ("✓ [Assertion", "✗ [Assertion")


class CADTestGenerator:
    """Writes tests for one sample at a time; see the module docstring for the steps.

    ``mutations_dir`` is the output of ``generate_mutations`` (or any folder with
    ``<sample_id>/mutations/generated_mutations.json``); a sample with no
    mutations file there fails. ``None`` writes tests without mutations. The
    paper's settings are the defaults; ``scale_augmentations`` was on for the abstract split and
    off for the detailed one.
    """

    name = "cadtests"

    def __init__(
        self,
        provider: str,
        model: str,
        mutations_dir: Path | None,
        api_key: str | None = None,
        max_tokens: int | None = None,
        timeout: float = 900,
        max_refinement_rounds: int = 4,
        reference_augmentations: int = 5,
        mutation_augmentations: int = 3,
        scale_augmentations: bool = False,
    ):
        self.provider = provider
        self.model = model
        self.mutations_dir = Path(mutations_dir) if mutations_dir is not None else None
        self.max_tokens = max_tokens
        self.timeout = timeout
        self.max_refinement_rounds = max_refinement_rounds
        self.reference_augmentations = reference_augmentations
        self.mutation_augmentations = mutation_augmentations
        self.scale_augmentations = scale_augmentations
        kwargs: dict[str, Any] = {"api_key": api_key}
        # Unset: the model's own maximum reply length. The temperature is the
        # provider's default: the paper run did not record one.
        if max_tokens is not None:
            kwargs["max_tokens"] = max_tokens
        self.client = get_model(provider, model, **kwargs)

    def describe(self) -> dict[str, Any]:
        return {
            "method": self.name,
            "provider": self.provider,
            "model": self.model,
            "max_tokens": self.max_tokens or getattr(self.client, "max_tokens", None),
            "timeout": self.timeout,
            "mutations_dir": str(self.mutations_dir) if self.mutations_dir is not None else None,
            "max_refinement_rounds": self.max_refinement_rounds,
            "reference_augmentations": self.reference_augmentations,
            "mutation_augmentations": self.mutation_augmentations,
            "scale_augmentations": self.scale_augmentations,
        }

    # ------------------------------------------------------------------ sample

    def generate(
        self, sample: Sample, output_dir: Path, stop: threading.Event | None = None
    ) -> GenerationResult:
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        # The scripts that run export shapes (as in the paper run); they go to a folder deleted afterwards.
        with tempfile.TemporaryDirectory(prefix="cadtests_") as scratch:
            return self._generate(sample, output_dir, Path(scratch), stop)

    def _generate(
        self, sample: Sample, output_dir: Path, run_dir: Path, stop: threading.Event | None
    ) -> GenerationResult:
        """``run_dir`` takes the shapes the scripts export."""
        start_time = time.time()
        calls: list[dict[str, Any]] = []

        def result(success: bool, error: str | None = None, **meta: Any) -> GenerationResult:
            return GenerationResult(
                success=success, error=error, generation_time=time.time() - start_time,
                metadata={"llm_calls": calls, **meta},
            )

        prompt, reference_code = sample.prompt, sample.code
        (output_dir / "prompt.txt").write_text(prompt, encoding="utf-8")
        (output_dir / "reference_code.py").write_text(reference_code, encoding="utf-8")

        problem = check_reference(reference_code, run_dir / "ground_truth.stl", self.timeout)
        if problem:
            return result(False, f"Reference code rejected: {problem}")
        # Before any LLM call: a sample whose mutations are missing fails here,
        # rather than getting tests that were never refined.
        mutations: list[dict[str, Any]] = []
        if self.mutations_dir is not None:
            try:
                mutations = load_mutations(self.mutations_dir, sample.sample_id)
            except FileNotFoundError as e:
                return result(False, str(e))
        _check_stop(stop)

        # 1. The LLM writes the tests from the prompt.
        messages = [
            {"role": "system", "content": system_prompt()},
            {"role": "user", "content": format_user_generation_request(prompt)},
        ]
        content = self._ask(messages, calls, stop)
        messages.append({"role": "assistant", "content": content})
        transcript = messages  # the longest conversation so far: each round extends it
        _save_json(output_dir / "conversation.json", {"messages": transcript, "rounds": []})
        try:
            tests = parse_assertions_json(content)
            ensure_assertion_ids(tests)
        except (json.JSONDecodeError, ValueError) as e:
            (output_dir / "assertion_generation_error.txt").write_text(
                f"Error: {e}\n\nRaw Response:\n{content}", encoding="utf-8"
            )
            return result(False, f"Failed to parse JSON assertions: {e}")

        # 2. Run them on the reference; keep those that pass.
        gt_validation = self._run_on_reference(reference_code, tests, run_dir, "groundtruth_filter_initial", stop)
        gt_results = gt_validation["assertion_results"]
        if _crashed(gt_validation["execution_result"]):
            (output_dir / "failed_code_with_assertions_initial.py").write_text(
                reference_code + build_assertions_code(tests), encoding="utf-8"
            )
            return result(False, "Ground truth assertion execution failed before any assertions ran.")
        passed = filter_passed_assertions(tests, set(gt_results.get("failed_assertion_ids", [])))

        # 3. Run the passing tests on the reviewed mutations.
        mutation_dir = run_dir / "mutations"
        mutation_results = None
        if mutations:
            mutation_dir.mkdir(parents=True, exist_ok=True)
            mutation_results = self._run_on_mutations(mutations, passed, mutation_dir, stop)

        # 4. Refinement rounds, with the reference and the mutations as feedback.
        history: list[dict[str, Any]] = []
        if self.max_refinement_rounds > 0 and mutations:
            current = tests
            current_gt = gt_results
            current_gt_aug = gt_validation.get("augmentation_results", [])
            current_mut = mutation_results
            for iteration in range(1, self.max_refinement_rounds + 1):
                gt_aug_failures = sum(
                    1 for ar in current_gt_aug if ar["assertion_results"].get("failed_assertions", 0) > 0
                )
                if (
                    current_gt.get("failed_assertions", 0) == 0
                    and (current_mut is None or current_mut.get("mutations_not_caught", 0) == 0)
                    and gt_aug_failures == 0
                    and count_mutation_aug_not_caught(current_mut) == 0
                ):
                    break  # nothing left to fix

                refined = self._refine(
                    prompt, current, current_gt, current_mut or {}, messages, iteration,
                    output_dir, current_gt_aug, calls, stop,
                )
                transcript = refined.pop("sent_messages", transcript)
                history.append(refined)
                if not refined.get("refinement_performed"):
                    break
                current = refined["refined_assertions"]
                messages = refined.get("conversation_messages", messages)

                gt_validation = self._run_on_reference(
                    reference_code, current, run_dir, f"unified_iter{iteration}", stop
                )
                current_gt = gt_validation["assertion_results"]
                current_gt_aug = gt_validation.get("augmentation_results", [])
                if _crashed(gt_validation["execution_result"]):
                    break  # as in the paper: the round's tests are kept, then filtered below
                passing = filter_passed_assertions(current, set(current_gt.get("failed_assertion_ids", [])))
                current_mut = self._run_on_mutations(mutations, passing, mutation_dir, stop)

            tests = current
            gt_results = current_gt
            passed = filter_passed_assertions(tests, set(gt_results.get("failed_assertion_ids", [])))
            mutation_results = current_mut

        # 5. Save.
        failed_ids = set(gt_results.get("failed_assertion_ids", []))
        (output_dir / "code_with_assertions_final.py").write_text(
            reference_code + build_assertions_code(passed), encoding="utf-8"
        )
        _save_json(output_dir / "generated_assertions.json", passed)
        rounds = [
            {"round": i, "changed": bool(h.get("refinement_performed")), "reason": h.get("reason"),
             "changes": h.get("changes", {})}
            for i, h in enumerate(history, 1)
        ]
        _save_json(output_dir / "conversation.json", {"messages": transcript, "rounds": rounds})
        _save_json(output_dir / "results.json", _results(tests, gt_validation, mutation_results))
        changes = {
            k: sum(h.get("changes", {}).get(c, 0) for h in history)
            for k, c in (("added", "new"), ("updated", "updated"), ("deleted", "deleted"))
        }
        changes["net_change"] = changes["added"] - changes["deleted"]
        summary = {
            "cadtests": len(passed),
            "failed_on_reference": len(failed_ids),
            "mutations": len(mutations),
            "mutations_caught": (mutation_results or {}).get("mutations_caught", 0),
            "detection_rate_percent": (mutation_results or {}).get("detection_rate_percent"),
            "refinement_rounds": len(history),
            "test_changes": changes,
        }
        if not passed:
            return result(False, "No test passed on the reference.", **summary)
        return result(True, **summary)

    # ------------------------------------------------------------- LLM calls

    def _ask(
        self, messages: list[dict[str, str]], calls: list[dict[str, Any]], stop: threading.Event | None
    ) -> str:
        response, info = invoke(self.client, [(m["role"], m["content"]) for m in messages])
        calls.append(info)
        _check_stop(stop)
        content = _normalize_response_content(getattr(response, "content", response))
        if not content:
            raise ValueError("Model returned empty response content.")
        return content

    def _refine(
        self,
        prompt: str,
        current_assertions: list[dict[str, Any]],
        ground_truth_results: dict[str, Any],
        mutation_test_results: dict[str, Any],
        conversation_messages: list[dict[str, str]],
        iteration: int,
        output_dir: Path,
        gt_augmentation_results: list[dict[str, Any]],
        calls: list[dict[str, Any]],
        stop: threading.Event | None,
    ) -> dict[str, Any]:
        """One refinement round: send the failures, apply the reply's changes."""
        no_change = {"new": 0, "updated": 0, "deleted": 0}
        failed_assertion_ids = ground_truth_results.get("failed_assertion_ids", [])
        uncaught_mutations, caught_mutations = [], []
        for m in mutation_test_results.get("mutation_details", []):
            if m.get("test_status") == "ERROR":
                continue
            (caught_mutations if m.get("was_caught") else uncaught_mutations).append(m)

        gt_aug_failures = [
            ar for ar in gt_augmentation_results if ar["assertion_results"].get("failed_assertions", 0) > 0
        ]
        has_augmentation_issues = bool(gt_aug_failures) or count_mutation_aug_not_caught(mutation_test_results) > 0
        if not failed_assertion_ids and not uncaught_mutations and not has_augmentation_issues:
            return {
                "refinement_performed": False, "reason": "No issues to fix",
                "refined_assertions": current_assertions,
                "conversation_messages": conversation_messages, "changes": no_change,
            }

        refinement_messages = conversation_messages.copy()
        if not any("TASK: Add or Update Assertions" in m.get("content", "") for m in refinement_messages):
            refinement_messages.append({"role": "user", "content": UNIFIED_REFINEMENT_PROMPT})
        observation = format_unified_refinement_request(
            prompt=prompt,
            current_assertions=current_assertions,
            ground_truth_failures=ground_truth_results,
            uncaught_mutations=uncaught_mutations,
            caught_mutations=caught_mutations,
            mutation_summary={
                k: mutation_test_results.get(k, 0)
                for k in ("total_mutations", "mutations_caught", "mutations_not_caught", "detection_rate_percent")
            },
            gt_augmentation_results=gt_augmentation_results,
        )
        refinement_messages.append({"role": "user", "content": observation})

        content = self._ask(refinement_messages, calls, stop)
        refinement_messages.append({"role": "assistant", "content": content})
        sent = {"sent_messages": refinement_messages}  # for conversation.json; not in the history

        try:
            updates = parse_assertions_json(content)
            refined_assertions = apply_assertion_refinements(current_assertions, updates)
        except Exception as e:
            return {
                "refinement_performed": False, "reason": f"Failed to parse/apply refinement: {e}",
                "refined_assertions": current_assertions,
                "conversation_messages": conversation_messages, "changes": no_change, **sent,
            }

        counts = {
            status: sum(1 for u in updates if isinstance(u, dict) and u.get("status") == status)
            for status in ("new", "updated", "deleted")
        }
        if sum(counts.values()) == 0:
            return {
                "refinement_performed": False, "reason": "No changes made by model",
                "refined_assertions": current_assertions,
                "conversation_messages": refinement_messages, "changes": no_change, **sent,
            }
        return {
            "refinement_performed": True,
            "refined_assertions": refined_assertions,
            "conversation_messages": refinement_messages,
            "changes": counts,
            "ground_truth_failures_addressed": failed_assertion_ids,
            "uncaught_mutations_targeted": [m.get("mutation_id") for m in uncaught_mutations],
            **sent,
        }

    # ------------------------------------------------------------- execution

    def _run_on_reference(
        self,
        reference_code: str,
        tests: list[dict[str, Any]],
        output_dir: Path,
        label: str,
        stop: threading.Event | None,
    ) -> dict[str, Any]:
        """Run the tests on the reference, then on its augmented copies."""
        assertions_code = build_assertions_code(tests)
        complete_code = reference_code + assertions_code
        execution_result = run_process(complete_code, timeout=self.timeout)
        _check_stop(stop)
        out: dict[str, Any] = {
            "execution_result": execution_result,
            "assertion_results": parse_assertion_results(execution_result, tests),
        }
        if self.reference_augmentations <= 0:
            return out

        augmentation_results = []
        for aug in generate_augmentations(num_samples=self.reference_augmentations, scale=self.scale_augmentations):
            stl_path = output_dir / f"augmented_{label}_aug{aug['id']}.stl"
            augmented_code = (
                reference_code + build_augmentation_code(aug)
                + f"\ncq.exporters.export(final_result, r'{stl_path}')\n" + assertions_code
            )
            aug_execution = run_process(augmented_code, timeout=self.timeout)
            _check_stop(stop)
            augmentation_results.append({
                "augmentation": aug,
                "execution_result": aug_execution,
                "assertion_results": parse_assertion_results(aug_execution, tests),
                "crashed": _crashed(aug_execution),
            })
        out["augmentation_results"] = augmentation_results
        return out

    def _run_on_mutations(
        self,
        mutations: list[dict[str, Any]],
        tests: list[dict[str, Any]],
        output_dir: Path,
        stop: threading.Event | None,
    ) -> dict[str, Any]:
        """Run the tests on each mutation and its augmented copies."""
        assertions_code = build_assertions_code(tests)
        augmentations = (
            generate_augmentations(num_samples=self.mutation_augmentations, scale=self.scale_augmentations)
            if self.mutation_augmentations > 0 else []
        )
        results: dict[str, Any] = {
            "total_mutations": len(mutations),
            "total_assertions": len(tests),
            "mutations_tested": 0,
            "mutations_caught": 0,
            "mutations_not_caught": 0,
            "mutation_details": [],
        }
        code_dir = output_dir / "mutation_codes"
        code_dir.mkdir(parents=True, exist_ok=True)
        for mutation in mutations:
            mutation_id = mutation.get("mutation_id")
            mutation_desc = mutation.get("mutation_description", "")
            mutation_code = mutation.get("modified_code", "")
            if not mutation_code:
                results["mutation_details"].append({
                    "mutation_id": mutation_id, "mutation_description": mutation_desc,
                    "test_status": "ERROR", "error": "missing modified_code",
                })
                continue
            if "cq.exporters.export" not in mutation_code:
                stl_file = code_dir / f"mutation_{mutation_id}.stl"
                mutation_code += f"\n\n# Export to STL\ncq.exporters.export(final_result, str('{stl_file}'))\n"

            full_code = mutation_code + "\n\n" + assertions_code
            execution_result = run_process(full_code, timeout=self.timeout)
            _check_stop(stop)
            output = execution_result.get("output", "")
            detail: dict[str, Any]
            if _crashed(execution_result):
                detail = {
                    "mutation_id": mutation_id,
                    "mutation_description": mutation_desc,
                    "prompt_requirement_connection": mutation.get("prompt_requirement_connection", ""),
                    "test_status": "ERROR",
                    "was_caught": None,
                    "has_execution_bug": True,
                    "execution_success": False,
                    "execution_output": output,
                }
            else:
                assertion_results = parse_assertion_results(execution_result, tests)
                failed_count = output.count("✗ [Assertion") - output.count("ERROR")
                error_count = output.count("ERROR")
                was_caught = (failed_count > 0) or (error_count > 0)
                results["mutations_caught" if was_caught else "mutations_not_caught"] += 1
                detail = {
                    "mutation_id": mutation_id,
                    "mutation_description": mutation_desc,
                    "prompt_requirement_connection": mutation.get("prompt_requirement_connection", ""),
                    "test_status": "CAUGHT" if was_caught else "NOT_CAUGHT",
                    "was_caught": was_caught,
                    "has_execution_bug": False,
                    "execution_success": execution_result.get("exit_code", 1) == 0,
                    "passed_assertions": assertion_results.get("passed_assertions", 0),
                    "failed_assertions": failed_count,
                    "failed_assertion_ids": assertion_results.get("failed_assertion_ids", []),
                    "assertion_errors": error_count,
                    "execution_output": output,
                }

            if augmentations:
                aug_results = []
                for aug in augmentations:
                    stl_path = code_dir / f"mutation_{mutation_id}_aug{aug['id']}.stl"
                    augmented_code = (
                        mutation_code + build_augmentation_code(aug)
                        + f"\ncq.exporters.export(final_result, r'{stl_path}')\n" + assertions_code
                    )
                    aug_exec = run_process(augmented_code, timeout=self.timeout)
                    _check_stop(stop)
                    aug_results.append({
                        "augmentation": aug,
                        "execution_result": aug_exec,
                        "assertion_results": parse_assertion_results(aug_exec, tests),
                        "crashed": _crashed(aug_exec),
                    })
                detail["augmentation_results"] = aug_results

            results["mutation_details"].append(detail)
            results["mutations_tested"] += 1

        tested = results["mutations_tested"]
        results["detection_rate_percent"] = round(results["mutations_caught"] / tested * 100.0, 2) if tested else 0.0
        return results


def mutations_file(mutations_dir: Path, sample_id: str) -> Path | None:
    """The mutations file of one sample: where ``generate_mutations`` writes it,
    or one of a few simpler layouts. None if there is none."""
    base = Path(mutations_dir)
    candidates = [
        base / sample_id / "generated_mutations.json",
        base / sample_id / "mutations" / "generated_mutations.json",
        base / "generated_models" / sample_id / "generated_mutations.json",
        base / "generated_models" / sample_id / "mutations" / "generated_mutations.json",
    ]
    return next((p for p in candidates if p.is_file()), None)


def load_mutations(mutations_dir: Path, sample_id: str) -> list[dict[str, Any]]:
    """The reviewed mutations (``human_eval: true``) of one sample.

    Raises FileNotFoundError if the sample has no mutations file, for example
    because ``generate_mutations`` kept none of its mutations.
    """
    path = mutations_file(mutations_dir, sample_id)
    if path is None:
        expected = Path(mutations_dir) / "generated_models" / sample_id / "mutations" / "generated_mutations.json"
        raise FileNotFoundError(
            f"No mutations for {sample_id}: expected {expected}. If generate_mutations failed on this "
            "sample, its generation.json says why. To write tests without mutations, use --no-mutations."
        )
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, list):
        raise ValueError(f"{path}: expected a JSON list of mutations")
    return [m for m in raw if isinstance(m, dict) and m.get("human_eval") is True]


_PASSED_RE = re.compile(r"✓ \[Assertion (\d+)\] PASSED")


def _ids(execution_result: dict[str, Any]) -> dict[str, Any]:
    """Which tests passed, failed and raised, from a run's output."""
    output = execution_result.get("output", "")
    split = split_assertion_failure_ids(output)
    return {
        "passed": [int(m) for m in _PASSED_RE.findall(output)],
        "failed": split["failed"],
        "errors": split["errors"],
        "crashed": _crashed(execution_result),
    }


def _results(
    tests: list[dict[str, Any]], gt_validation: dict[str, Any], mutation_results: dict[str, Any] | None
) -> dict[str, Any]:
    """results.json: the last run of each test on the reference and its copies, and on the mutations."""
    reference = _ids(gt_validation["execution_result"])
    reference["copies"] = [
        {"augmentation": ar["augmentation"], **_ids(ar["execution_result"])}
        for ar in gt_validation.get("augmentation_results", [])
    ]
    failed = set(reference["failed"]) | set(reference["errors"])
    out: dict[str, Any] = {
        "reference": reference,
        "tests_failed_on_reference": [t for t in tests if t.get("assertion_id") in failed],
        "mutations": [],
    }
    if mutation_results:
        out["mutation_summary"] = {
            k: mutation_results.get(k)
            for k in ("total_mutations", "mutations_tested", "mutations_caught",
                      "mutations_not_caught", "detection_rate_percent")
        }
        for d in mutation_results.get("mutation_details", []):
            entry: dict[str, Any] = {
                "mutation_id": d.get("mutation_id"),
                "mutation_description": d.get("mutation_description"),
                "status": d.get("test_status"),
            }
            if "execution_output" in d:
                ids = _ids({"output": d["execution_output"], "exit_code": 0 if d.get("execution_success") else 1})
                entry["caught_by"] = sorted(set(ids["failed"]) | set(ids["errors"]))
                if d.get("has_execution_bug"):
                    entry["error"] = d["execution_output"][-2000:]
            elif d.get("error"):
                entry["error"] = d["error"]
            entry["copies"] = []
            for ar in d.get("augmentation_results", []):
                ids = _ids(ar["execution_result"])
                entry["copies"].append({
                    "augmentation": ar["augmentation"],
                    "caught_by": sorted(set(ids["failed"]) | set(ids["errors"])),
                    "crashed": ids["crashed"],
                })
            out["mutations"].append(entry)
    return out


def _crashed(execution_result: dict[str, Any]) -> bool:
    """The script failed before any test printed its result."""
    output = execution_result.get("output", "")
    return execution_result.get("exit_code", 1) != 0 and not any(m in output for m in _MARKERS)


def _normalize_response_content(content: Any) -> str:
    """Reply text: a string stripped, or the text parts of a list joined."""
    if content is None:
        return ""
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        chunks: list[str] = []
        for item in content:
            if isinstance(item, str):
                if item.strip():
                    chunks.append(item.strip())
                continue
            if isinstance(item, dict):
                text = item.get("text") or item.get("content")
                if isinstance(text, str) and text.strip():
                    chunks.append(text.strip())
        return "\n".join(chunks).strip()
    return str(content).strip()


def _check_stop(stop: threading.Event | None) -> None:
    if stop is not None and stop.is_set():
        raise Interrupted


def _save_json(path: Path, data: Any) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
