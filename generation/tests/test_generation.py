"""Offline tests: a scripted chat model stands in for the LLM, and the generated
CadQuery code is really executed."""
from __future__ import annotations

import hashlib
import json
import threading
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from cadtestbench_generation import llm
from cadtestbench_generation.common import Interrupted, read_skill
from cadtestbench_generation.llm import FatalAPIError
from cadtestbench_generation.methods import (
    METHODS,
    cadtests,
    cadtests_log,
    react,
    skilled,
    ten_shots,
)
from cadtestbench_generation.paper_runs import resolve_settings
from cadtestbench_generation.runner import run_generation

GOOD = '''Thought: a box.
Action:
```python
import cadquery as cq

def create_cad() -> cq.Workplane:
    result = cq.Workplane("XY").box(10, 10, 5)
    assert abs(result.val().Volume() - 500) < 1e-6
    return result

final_result = create_cad()
cq.exporters.export(final_result, "prediction.stl")
```'''
BROKEN = GOOD.replace("box(10, 10, 5)", "box(10, 10, undefined_name)")
TERMINATE = "Thought: TERMINATE"


class StatusError(Exception):
    """Stands in for a provider's HTTP error."""

    def __init__(self, status_code):
        super().__init__(f"HTTP {status_code}")
        self.status_code = status_code


class _Response:
    def __init__(self, content):
        self.content = content
        self.response_metadata = {"model_name": "test-model-2026-01-01", "finish_reason": "stop"}
        self.usage_metadata = {"input_tokens": 100, "output_tokens": 10}


class ScriptedModel:
    """Each prompt has a queue of replies; an exception in the queue is raised instead."""

    def __init__(self, scripts, on_invoke=None):
        self.scripts = {k: list(v) for k, v in scripts.items()}
        self.calls = []
        self.on_invoke = on_invoke

    def invoke(self, messages):
        self.calls.append(list(messages))
        if self.on_invoke:
            self.on_invoke()
        users = [m[1] for m in messages if m[0] == "user"]
        key = next(k for k in self.scripts if any(u == k or f"\n\n{k}\n\n" in u for u in users))
        reply = self.scripts[key].pop(0)
        if isinstance(reply, Exception):
            raise reply
        return _Response(reply)


@pytest.fixture(autouse=True)
def no_retry_wait(monkeypatch):
    monkeypatch.setattr(llm.time, "sleep", lambda s: None)


def _dataset(root: Path, prompts: dict, partition: str = "abstract") -> str:
    (root / "samples").mkdir(parents=True)
    pq.write_table(
        pa.table({
            "sample_id": list(prompts),
            "partition": [partition] * len(prompts),
            "prompt": list(prompts.values()),
        }),
        root / "samples" / f"{partition}.parquet",
    )
    return str(root)


def _react(scripts, **kwargs):
    gen = METHODS["CADTests"](provider="openai", model="test", api_key="sk-test", max_iterations=2)
    gen.client = ScriptedModel(scripts, **kwargs)
    return gen


def _status(out: Path, sid: str) -> dict:
    return json.loads((out / "generated_models" / sid / "generation.json").read_text())


def test_prompts_are_the_paper_prompts():
    expected = {
        skilled: "08ad516b31c55aaf38fa32d59d461ce368e8ac0d823974a0c4a24b5e60ec9d47",
        ten_shots: "6820e02d6b168bf6256802965351acec811dd3cd717967da8636f99de666dabb",
        react: "e24193f07394a22c279deef5dec610c444783f6ce36b0c8f569b9b4920168016",
        cadtests: "91aebaf64b7defe4bce85040f52993fec6bbb781898ece9615b69e296800940d",
        cadtests_log: "d5ad0b25b83952b346dd9af7c19dd9e4d718d46c2119020650dc4ad9964d13a5",
    }
    for module, digest in expected.items():
        assert hashlib.sha256(module.SYSTEM_PROMPT.encode()).hexdigest() == digest, module.__name__
    assert "CADQUERY" in read_skill("cadquery_skills.md").upper()
    assert read_skill("assert_skill.md").strip()
    assert list(METHODS) == ["10-shots", "Skilled", "React", "CADTests", "CADTests_Log"]


def test_paper_settings():
    s = resolve_settings("react", "claude-4.6-sonnet", "abstract")
    assert (s["provider"], s["model"], s["max_tokens"], s["timeout"]) == ("claude", "claude-sonnet-4-6", 15000, 3000)
    assert resolve_settings("React", "Claude-4.6-Sonnet", "detailed")["max_tokens"] == 2000
    # Claude single-shot runs uncapped by default; --max-tokens 1024 reproduces the paper.
    assert resolve_settings("Skilled", "Claude-4.6-Sonnet", "abstract")["max_tokens"] == 15000
    s = resolve_settings("Skilled", "Claude-4.6-Sonnet", "abstract", max_tokens=1024)
    assert s["max_tokens"] == 1024 and s["paper_settings"] is False
    assert "max_tokens" not in resolve_settings("10-shots", "GPT-5.2", "detailed")
    with pytest.raises(ValueError):
        resolve_settings("React", "some-new-llm", "abstract")
    s = resolve_settings("React", "some-new-llm", "abstract", provider="openai", model="gpt-4.1")
    assert s["paper_settings"] is False and s["max_iterations"] == 4


def test_single_shot_writes_code_and_trace(tmp_path):
    gen = METHODS["Skilled"](provider="openai", model="test", api_key="sk-test")
    gen.client = ScriptedModel({"A box": [GOOD]})
    result = gen.generate("A box", tmp_path / "s1")
    assert result.success, result.error
    assert str(tmp_path / "s1" / "gpt_generated.stl") in (tmp_path / "s1" / "gpt_generated.py").read_text()
    assert (tmp_path / "s1" / "prompt.txt").read_text() == "A box"
    trace = json.loads((tmp_path / "s1" / "trace.json").read_text())
    assert trace["raw_response"] == GOOD and trace["llm"]["model"] == "test-model-2026-01-01"
    # Skilled sends the skills file before the prompt.
    assert [m[0] for m in gen.client.calls[0]] == ["system", "user", "assistant", "user"]


def test_react_run_layout_resume_and_fallback(tmp_path):
    dataset = _dataset(tmp_path / "data", {"00000001": "A box", "00000002": "A broken box"})
    gen = _react({"A box": [GOOD, TERMINATE], "A broken box": [BROKEN, BROKEN]})
    settings = resolve_settings("CADTests", "GPT-5.2", "abstract")
    out = tmp_path / "runs"

    summary = run_generation(settings, out, dataset=dataset, generator=gen)
    assert (summary["successful"], summary["failed"], summary["errors"]) == (1, 1, 0)
    assert summary["llm_calls"] == 4 and summary["models_reported"] == ["test-model-2026-01-01"]

    ok = _status(out, "00000001")
    assert ok["outcome"] == "success" and ok["input_tokens"] == 200
    failed_dir = out / "generated_models" / "00000002"
    failed = _status(out, "00000002")
    assert failed["outcome"] == "failed"
    # As in the released baselines, a failed ReAct sample keeps its last attempt.
    assert failed["gpt_generated_from"] == "react_attempt_2.py"
    assert (failed_dir / "gpt_generated.py").read_text() == (failed_dir / "react_attempt_2.py").read_text()
    second_call = [c for c in gen.client.calls if any("A broken box" in str(m[1]) for m in c)][1]
    assert second_call[-1][1].startswith("Observation: Execution failed (exit_code=1).")
    assert json.loads((out / "config.json").read_text())["settings"]["model"] == "gpt-5.2"

    # Resume: nothing to do. --retry-failed redoes only the failed sample, from a clean folder.
    calls_before = len(gen.client.calls)
    run_generation(settings, out, dataset=dataset, generator=gen)
    assert len(gen.client.calls) == calls_before
    gen.client.scripts["A broken box"] = [GOOD, TERMINATE]
    summary = run_generation(settings, out, dataset=dataset, generator=gen, retry_failed=True)
    assert summary["successful"] == 2
    assert not (failed_dir / "react_attempt_2.py").exists()


def test_api_errors_are_retried_or_left_for_the_next_run(tmp_path):
    dataset = _dataset(tmp_path / "data", {"00000001": "A box", "00000002": "Another box"})
    gen = _react({
        "A box": [StatusError(429), StatusError(503), GOOD, TERMINATE],  # retried, then fine
        "Another box": [GOOD, StatusError(400)],  # not retried: an error, not a failure
    })
    settings = resolve_settings("CADTests", "GPT-5.2", "abstract")
    out = tmp_path / "runs"

    summary = run_generation(settings, out, dataset=dataset, generator=gen)
    assert (summary["successful"], summary["failed"], summary["errors"]) == (1, 0, 1)
    assert _status(out, "00000002")["outcome"] == "error"
    # Code from a trajectory cut short is not left for the evaluator.
    assert not (out / "generated_models" / "00000002" / "gpt_generated.py").exists()

    # A plain rerun redoes the error sample only.
    gen.client.scripts["Another box"] = [GOOD, TERMINATE]
    summary = run_generation(settings, out, dataset=dataset, generator=gen)
    assert (summary["successful"], summary["errors"]) == (2, 0)


def test_rejected_key_stops_the_run(tmp_path):
    dataset = _dataset(tmp_path / "data", {"00000001": "A box", "00000002": "Another box"})
    gen = _react({"A box": [StatusError(401)], "Another box": [StatusError(401)]})
    out = tmp_path / "runs"
    with pytest.raises(FatalAPIError):
        run_generation(resolve_settings("CADTests", "GPT-5.2", "abstract"), out, dataset=dataset, generator=gen)
    assert not list((out / "generated_models").glob("*/generation.json"))


def test_stopping_records_nothing_in_progress(tmp_path):
    dataset = _dataset(tmp_path / "data", {"00000001": "A box"})
    stop = threading.Event()
    gen = _react({"A box": [GOOD, TERMINATE]}, on_invoke=stop.set)
    out = tmp_path / "runs"
    with pytest.raises(Interrupted):
        run_generation(resolve_settings("CADTests", "GPT-5.2", "abstract"), out, dataset=dataset,
                       generator=gen, stop=stop)
    assert not (out / "generated_models" / "00000001" / "generation.json").exists()
