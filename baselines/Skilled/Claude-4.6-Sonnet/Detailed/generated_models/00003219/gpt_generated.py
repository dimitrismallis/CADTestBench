
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Create a cylinder with height 1.23718 and radius 0.27226
    # Centered on the XY plane, extending in the +Z direction
    final_result = (
        cq.Workplane("XY")
        .cylinder(height=1.23718, radius=0.27226)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00003219/gpt_generated.stl")