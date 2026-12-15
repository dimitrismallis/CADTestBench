
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    outer_size = 120.0          # outer square side length
    outer_corner_r = 12.0       # outer corner fillet radius
    height = 40.0               # mold height (extrusion distance)

    wall = 4.0                  # wall thickness (controls inner size)
    inner_corner_r = 10.0       # inner corner fillet radius (rounded edges)

    inner_size = outer_size - 2.0 * wall
    inner_corner_r = min(inner_corner_r, max(0.1, inner_size / 2.0 - 0.1))

    # --- Outer solid: rounded-corner square extruded up ---
    result = (
        cq.Workplane("XY")
        .rect(outer_size, outer_size)
        .vertices()
        .fillet(outer_corner_r)
        .extrude(height)
    )

    # --- Inner cut: slightly smaller rounded-corner square, centered, cut down same depth ---
    result = (
        result
        .faces(">Z").workplane()
        .rect(inner_size, inner_size)
        .vertices()
        .fillet(inner_corner_r)
        .cutBlind(-height)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00997753/gpt_generated.stl")