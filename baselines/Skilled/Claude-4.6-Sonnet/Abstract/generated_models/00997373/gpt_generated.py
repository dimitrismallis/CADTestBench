
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    length = 80.0      # long dimension
    width  = 30.0      # short dimension
    height = 8.0       # extrusion height (small amount)

    hole_diameter = 5.0
    hole_margin   = 8.0    # distance from the short edge to the first hole
    hole_spacing  = 8.0    # spacing between holes (center-to-center)
    hole_offset_y = 0.0    # holes centered along the width axis

    # --- Base rectangular solid ---
    base = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
    )

    # --- Three holes aligned with the short side, towards one end ---
    # Place holes near the -X end of the rectangle.
    # The rectangle is centered at origin, so -X end is at x = -length/2.
    # First hole center at x = -length/2 + hole_margin, then spaced along X.

    x_start = -length / 2 + hole_margin

    hole_centers = [
        (x_start + i * hole_spacing, hole_offset_y)
        for i in range(3)
    ]

    final_result = (
        base
        .faces(">Z")
        .workplane()
        .pushPoints(hole_centers)
        .hole(hole_diameter)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00997373/gpt_generated.stl")