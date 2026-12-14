"""Offline tests for `cadtestbench generate`: a scripted chat model stands in for
the LLM, and the generated CadQuery code is really executed."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

pytest.importorskip("langchain_openai")
pa = pytest.importorskip("pyarrow")
pq = pytest.importorskip("pyarrow.parquet")

from cadtestbench.generation.paper_configs import resolve_settings  # noqa: E402
from cadtestbench.generation.prompts import FEW_SHOT_SYSTEM_PROMPT, SINGLE_SHOT_SYSTEM_PROMPT  # noqa: E402
from cadtestbench.generation.react import ReactGenerator  # noqa: E402
from cadtestbench.generation.result import read_skill  # noqa: E402
from cadtestbench.generation.runner import run_generation  # noqa: E402
from cadtestbench.generation.single_shot import SingleShotGenerator  # noqa: E402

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


class _Response:
    def __init__(self, content):
        self.content = content


class ScriptedModel:
    """Replies from a per-prompt script; the step is the number of assistant turns so far."""

    def __init__(self, scripts):
        self.scripts = scripts
        self.calls = []

    def invoke(self, messages):
        self.calls.append(list(messages))
        users = [m[1] for m in messages if m[0] == "user"]
        key = next(k for k in self.scripts if any(u == k or f"\n\n{k}\n\n" in u for u in users))
        step = sum(1 for m in messages if m[0] == "assistant" and m[1] not in ("ok",) and not m[1].startswith("Understood"))
        return _Response(self.scripts[key][step])


def _write_prompts(root: Path, partition: str, prompts: dict) -> Path:
    (root / "samples").mkdir(parents=True)
    table = pa.table({
        "sample_id": list(prompts),
        "partition": [partition] * len(prompts),
        "prompt": list(prompts.values()),
    })
    pq.write_table(table, root / "samples" / f"{partition}.parquet")
    return root


def test_skill_files_and_prompts_ship_with_package():
    assert "CADQUERY" in read_skill("cadquery_skills.md").upper()
    assert read_skill("assert_skill.md").strip()
    assert FEW_SHOT_SYSTEM_PROMPT.startswith(SINGLE_SHOT_SYSTEM_PROMPT[:300])
    assert "### Example 1" in FEW_SHOT_SYSTEM_PROMPT


def test_paper_settings():
    s = resolve_settings("react", "claude-4.6-sonnet", "abstract")
    assert (s["provider"], s["model"], s["max_tokens"], s["timeout"]) == ("claude", "claude-sonnet-4-6", 15000, 3000)
    s = resolve_settings("React", "Claude-4.6-Sonnet", "detailed")
    assert (s["max_tokens"], s["timeout"]) == (2000, 120)
    assert s["paper_settings"] is True
    with pytest.raises(ValueError):
        resolve_settings("React", "some-new-llm", "abstract")
    s = resolve_settings("React", "some-new-llm", "abstract", provider="openai", model="gpt-4.1")
    assert s["paper_settings"] is False and s["max_iterations"] == 4


def test_single_shot_writes_code_and_runs_it(tmp_path):
    gen = SingleShotGenerator("Skilled", provider="openai", model="test", api_key="sk-test")
    gen.client = ScriptedModel({"A box": [GOOD]})
    result = gen.generate("A box", tmp_path / "s1")
    assert result.success, result.error
    code = (tmp_path / "s1" / "gpt_generated.py").read_text()
    assert str(tmp_path / "s1" / "gpt_generated.stl") in code
    assert (tmp_path / "s1" / "prompt.txt").read_text() == "A box"
    # Skilled sends the skills file before the prompt
    sent = gen.client.calls[0]
    assert [m[0] for m in sent] == ["system", "user", "assistant", "user"]


def test_react_run_layout_resume_and_fallback(tmp_path):
    dataset = _write_prompts(tmp_path / "data", "abstract", {"00000001": "A box", "00000002": "A broken box"})
    gen = ReactGenerator("CADTests", provider="openai", model="test", api_key="sk-test", max_iterations=2)
    gen.client = ScriptedModel({
        "A box": [GOOD, "Thought: TERMINATE"],
        "A broken box": [BROKEN, BROKEN],
    })
    settings = resolve_settings("CADTests", "GPT-5.2", "abstract")
    out = tmp_path / "runs" / "CADTests" / "GPT-5.2" / "Abstract"

    summary = run_generation(settings, out, dataset=str(dataset), generator=gen)
    assert (summary["successful"], summary["failed"]) == (1, 1)

    ok = out / "generated_models" / "00000001"
    assert json.loads((ok / "generation.json").read_text())["success"] is True
    assert (ok / "gpt_generated.py").exists() and (ok / "react_trace.json").exists()

    failed = out / "generated_models" / "00000002"
    status = json.loads((failed / "generation.json").read_text())
    assert status["success"] is False
    # As in the released baselines, a failed ReAct sample keeps its last attempt.
    assert status["gpt_generated_from"] == "react_attempt_2.py"
    assert (failed / "gpt_generated.py").read_text() == (failed / "react_attempt_2.py").read_text()

    # The failed attempt's error was reported to the model as a runtime error.
    second_call = [c for c in gen.client.calls if any("A broken box" in str(m[1]) for m in c)][1]
    assert second_call[-1][1].startswith("Observation: Execution failed (exit_code=1).")

    config = json.loads((out / "config.json").read_text())
    assert config["settings"]["model"] == "gpt-5.2"

    # Resume: nothing left to do; --retry-failed runs only the failed sample again.
    calls_before = len(gen.client.calls)
    run_generation(settings, out, dataset=str(dataset), generator=gen)
    assert len(gen.client.calls) == calls_before
    gen.client.scripts["A broken box"] = [GOOD, "Thought: TERMINATE"]
    summary = run_generation(settings, out, dataset=str(dataset), generator=gen, retry_failed=True)
    assert summary["successful"] == 2
    # The retried sample starts clean: no attempt file is left from the failed run.
    assert not (failed / "react_attempt_2.py").exists()
    assert "gpt_generated_from" not in json.loads((failed / "generation.json").read_text())
