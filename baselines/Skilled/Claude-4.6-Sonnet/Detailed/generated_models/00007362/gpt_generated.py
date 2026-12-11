
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Create a rectangular prism centered at the origin
    # Length = 0.75, Width = 0.06429, Height = 0.03929
    length = 0.75
    width  = 0.06429
    height = 0.03929

    # By default, .box() centers the solid at the workplane origin
    final_result = (
        cq.Workplane("XY")
        .box(length, width, height, centered=True)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00007362/gpt_generated.stl")