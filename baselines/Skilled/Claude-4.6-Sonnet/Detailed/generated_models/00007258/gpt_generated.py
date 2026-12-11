
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Create a rectangular prism centered at the origin
    # Length = 0.19091, Width = 0.01705, Height = 0.75
    final_result = (
        cq.Workplane("XY")
        .box(0.19091, 0.01705, 0.75, centered=True)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00007258/gpt_generated.stl")