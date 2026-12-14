
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    outer_length  = 1.5       # outer dimension in X
    outer_width   = 1.5       # outer dimension in Y
    padding       = 0.17649   # wall thickness (inside padding)
    height        = 0.00265   # extrusion height

    # Inner dimensions
    inner_length = outer_length - 2 * padding
    inner_width  = outer_width  - 2 * padding

    # Build the frame:
    # 1. Create the outer rectangle as a solid extrusion
    # 2. Subtract the inner rectangle to form the frame
    outer = (
        cq.Workplane("XY")
        .rect(outer_length, outer_width)
        .extrude(height)
    )

    inner = (
        cq.Workplane("XY")
        .rect(inner_length, inner_width)
        .extrude(height)
    )

    final_result = outer.cut(inner)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00038614/gpt_generated.stl")