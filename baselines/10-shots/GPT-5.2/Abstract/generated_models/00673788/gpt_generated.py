
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    square_size = 120.0     # side length of the square
    thickness = 6.0         # slight extrusion height

    # Right-triangle cutout from the bottom-right corner (in XY)
    # Bottom-right corner of the square is at (+square_size/2, -square_size/2)
    tri_leg_x = 55.0        # triangle leg along +X direction
    tri_leg_y = 45.0        # triangle leg along +Y direction (from bottom edge upward)

    hx = square_size / 2.0
    hy = square_size / 2.0

    # Base square plate
    base = cq.Workplane("XY").rect(square_size, square_size).extrude(thickness)

    # Triangle profile positioned so its right-angle corner coincides with the square's bottom-right corner
    # Triangle points (counter-clockwise):
    # A: (hx, -hy)  -> right angle at square corner
    # B: (hx - tri_leg_x, -hy) -> along bottom edge to the left
    # C: (hx, -hy + tri_leg_y) -> along right edge upward
    tri_pts = [
        (hx, -hy),
        (hx - tri_leg_x, -hy),
        (hx, -hy + tri_leg_y),
    ]

    cut = (
        cq.Workplane("XY")
        .polyline(tri_pts)
        .close()
        .extrude(thickness + 1.0)  # ensure full cut-through
    )

    final_result = base.cut(cut)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00673788/gpt_generated.stl")