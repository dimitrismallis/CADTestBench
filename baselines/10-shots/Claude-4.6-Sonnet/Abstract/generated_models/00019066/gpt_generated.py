
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Base rectangle dimensions
    width = 40.0
    length = 60.0   # length ≈ 1.5 × width
    thickness = 4.0  # marginal extrusion

    # Rod dimensions
    rod_w = 3.0      # very small cross-section
    rod_h = length * 3.0  # height = 3 × length of rectangle

    # Create the base flat rectangle (marginally extruded)
    base = (
        cq.Workplane("XY")
        .box(length, width, thickness, centered=True)
    )

    # Corner position (top-right corner of the base, on the top face)
    # Box is centered, so corners are at (±length/2, ±width/2)
    corner_x = length / 2 - rod_w / 2
    corner_y = width / 2 - rod_w / 2
    rod_z_start = thickness / 2  # top face of base

    # Create the small rod at the corner, rising upward
    rod = (
        cq.Workplane("XY")
        .workplane(offset=rod_z_start)
        .center(corner_x, corner_y)
        .rect(rod_w, rod_w)
        .extrude(rod_h)
    )

    result = base.union(rod)
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00019066/gpt_generated.stl")