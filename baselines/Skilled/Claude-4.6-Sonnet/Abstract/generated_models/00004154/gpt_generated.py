
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    width = 80.0       # rectangle width (mm)
    height = 50.0      # rectangle height (mm)
    radius = 10.0      # corner fillet radius (mm)
    extrude_depth = 15.0  # extrusion depth (mm)

    # --- Create rounded rectangle and extrude ---
    final_result = (
        cq.Workplane("XY")
        .rect(width, height)                  # draw rectangle centered at origin
        .vertices()                            # select all 4 corner vertices
        .fillet(radius)                        # round the corners with given radius
        .extrude(extrude_depth)               # extrude upward in +Z direction
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00004154/gpt_generated.stl")