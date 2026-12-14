
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Units are treated as mm by CadQuery; using the given "units" directly.
    side = 1.5
    height = 0.09375

    tri_bottom = 1.125   # along bottom edge from bottom-right corner toward left
    tri_right  = 1.3125  # along right edge from bottom-right corner toward up

    # Build the square as a plate with its bottom-left corner at (0,0)
    base = cq.Workplane("XY").box(side, side, height, centered=(False, False, False))

    # Cut a right triangle from the bottom-right corner (x=side, y=0)
    # Triangle vertices (in XY):
    # A: (side, 0)  bottom-right corner (right angle)
    # B: (side - tri_bottom, 0) along bottom edge to the left
    # C: (side, tri_right) along right edge upward
    cut_tri = (
        cq.Workplane("XY")
        .polyline([
            (side, 0.0),
            (side - tri_bottom, 0.0),
            (side, tri_right),
        ])
        .close()
        .extrude(height, combine=False)
    )

    final_result = base.cut(cut_tri)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00673788/gpt_generated.stl")