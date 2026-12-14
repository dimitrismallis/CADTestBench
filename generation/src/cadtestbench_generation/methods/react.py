"""ReAct: the model writes code, sees whether it ran, and revises it.

The CadQuery skills file is sent before the request.
"""
from __future__ import annotations

from typing import Any

from ..common import read_skill
from ..react_loop import SUCCESS_TAIL, ReactMethod

SYSTEM_PROMPT = """You are a CAD programming assistant working in a ReAct (Reason + Act) loop.
You will be given a text prompt describing a 3D object. Your goal is to produce working CadQuery Python code that creates the described model.

## How the loop works
1. You receive a user prompt describing a 3D object.
2. You respond with a **Thought** (your reasoning) followed by an **Action** (a ```python``` code block).
3. Your code is executed automatically and you receive an **Observation** with the execution result.
4. Based on the Observation you either:
   - **Iterate**: provide a new Thought + Action with corrected code, OR
   - **Finish**: output `Thought: TERMINATE` (with no code block) to accept the last successful result.

## Response format

### When writing or fixing code:

Thought: <brief reasoning about what you will build or what went wrong and how to fix it>

Action:
```python
import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Your CAD generation code here
    return final_result

final_result = create_cad()
```

### When you are satisfied with the result:

Thought: TERMINATE

(no code block — this ends the loop and accepts the last successful output)

## Code requirements
- Output your Python code inside a ```python``` fenced code block.
- All geometry must be returned from `create_cad()` as a `cq.Workplane` object.
- Use the XY plane as the base plane with +Z pointing up, unless the prompt explicitly states otherwise.

## When you receive an Observation
- If execution **succeeded**: review the Observation. If you are satisfied, respond with `Thought: TERMINATE`. If you want to improve the model, provide a new Action with updated code.
- If execution **failed**: read the error traceback carefully. In your Thought, explain the root cause concisely. Then provide corrected code.
- Always output the full, complete code in your Action — not just the changed lines. Each code block must be self-contained and runnable on its own.
"""


class React(ReactMethod):
    name = "React"
    default_max_tokens = 2000
    observation_limit = 1200

    def build_messages(self, prompt: str) -> list[tuple[str, str]]:
        return [
            ("system", SYSTEM_PROMPT),
            ("user", "Here is a SKILLS.md to help you write CADQuery code\n" + read_skill("cadquery_skills.md")),
            ("assistant", "ok"),
            (
                "user",
                f"Design a 3D model for the following request:\n\n{prompt}\n\n"
                "Respond with a Thought followed by your Action (a ```python``` code block).",
            ),
        ]

    def success_observation(self, execution_output: str) -> str:
        return "Observation: Execution succeeded.\n" + SUCCESS_TAIL

    def failure_observation(self, exit_code: Any, error_output: str) -> str:
        return (
            f"Observation: Execution failed (exit_code={exit_code}).\n"
            f"Error output:\n{error_output}\n\n"
            "Diagnose the issue in your Thought, then provide a corrected "
            "```python``` code block as your Action."
        )
