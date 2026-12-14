
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    L = 1.5
    H = 0.09375

    # Triangle leg lengths along the bottom and right edges from the bottom-right corner
    tri_bottom = 1.125   # along bottom edge to the left
    tri_right  = 1.3125  # along right edge upward

    # Base solid: 1.5 x 1.5 square extruded to height 0.09375
    base = cq.Workplane("XY").rect(L, L).extrude(H)

    # Cut a right triangle from the bottom-right corner.
    # With the rectangle centered on the origin, the bottom-right corner is at (L/2, -L/2).
    brx, bry = L / 2.0, -L / 2.0

    triangle_pts = [
        (brx, bry),                       # right angle at bottom-right corner
        (brx - tri_bottom, bry),          # along bottom edge to the left
        (brx, bry + tri_right),           # along right edge upward
    ]

    result = (
        base
        .faces(">Z").workplane()
        .polyline(triangle_pts).close()
        .cutThruAll()
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00673788/gpt_generated.stl")