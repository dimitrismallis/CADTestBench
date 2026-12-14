
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    base = 120.0                 # length of the base leg
    height = 260.0               # length of the vertical leg (a bit more than 2x base)
    thickness = 18.0             # extrusion thickness (Z)
    wall = 10.0                  # frame wall thickness in the sketch plane
    fillet_r = 3.0               # soften edges a bit

    # --- Build a hollow right triangle frame and extrude it ---
    # Outer right triangle points (right angle at origin)
    outer_pts = [(0, 0), (base, 0), (0, height)]

    # Inner triangle is offset inward by "wall" from the two legs and the hypotenuse.
    # For a right triangle with legs on axes, an inward offset can be approximated by:
    # x >= wall, y >= wall, and x/base + y/height <= 1 - wall * sqrt(1/base^2 + 1/height^2)
    k = math.sqrt(1.0 / (base * base) + 1.0 / (height * height))
    c = 1.0 - wall * k
    if c <= 0:
        raise ValueError("Wall thickness too large for the given base/height.")

    inner_pts = [
        (wall, wall),
        (base * c, wall),
        (wall, height * c),
    ]

    result = (
        cq.Workplane("XY")
        # Outer triangle
        .polyline(outer_pts).close()
        # Inner triangle (hole)
        .polyline(inner_pts).close()
        # Extrude as a frame
        .extrude(thickness)
        # Optional edge softening
        .edges("|Z").fillet(fillet_r)
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00980412/gpt_generated.stl")