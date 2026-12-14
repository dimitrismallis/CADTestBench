
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    length = 0.74999
    width  = 0.73843
    height = 0.11078
    fillet_radius = 0.038

    # Create a rounded rectangle (rect with filleted corners) and extrude it
    result = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
        .edges("|Z")
        .fillet(fillet_radius)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00521969/gpt_generated.stl")