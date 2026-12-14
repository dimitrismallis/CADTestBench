"""Skilled: the CadQuery skills file is sent before the request."""
from __future__ import annotations

from ..common import read_skill
from ..single_shot import SingleShotMethod

SYSTEM_PROMPT = """You are a CAD programming assistant. You will be given a text prompt describing a 3D object. Generate Python code using the CadQuery library that creates the described model.
Requirements:
- Output your Python code inside a ```python``` fenced code block.
- Always follow this exact structure:
    ```python
    import sys, os
    import math
    import numpy as np
    import cadquery as cq

    def create_cad()-> cq.Workplane:
        # --- Your CAD generation code goes here ---
        return final_result

    final_result = create_cad()

```
- All geometry must be returned as a cq.Workplane object.
- Use the XY plane as the base plane with +Z pointing up. This is the default orientation unless the prompt explicitly states otherwise.
"""


class Skilled(SingleShotMethod):
    name = "Skilled"

    def build_messages(self, prompt: str) -> list[tuple[str, str]]:
        return [
            ("system", SYSTEM_PROMPT),
            ("user", "Here is a SKILLS.md to help you write CADQuery code\n" + read_skill("cadquery_skills.md")),
            ("assistant", "ok"),
            ("user", prompt),
        ]
