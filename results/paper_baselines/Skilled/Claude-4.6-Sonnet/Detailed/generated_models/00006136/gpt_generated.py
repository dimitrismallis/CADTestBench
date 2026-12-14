
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define the right triangle dimensions
    base = 1.04094
    height = 0.465517
    extrude_depth = 0.75

    # Create the right triangle profile on the XY plane
    # The right angle is at the origin, base along X axis, height along Y axis
    result = (
        cq.Workplane("XY")
        .moveTo(0, 0)
        .lineTo(base, 0)
        .lineTo(0, height)
        .close()
        .extrude(extrude_depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00006136/gpt_generated.stl")