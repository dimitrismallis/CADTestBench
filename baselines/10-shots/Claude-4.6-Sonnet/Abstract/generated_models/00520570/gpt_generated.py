
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Trapezoid dimensions
    bottom_width = 80   # longer base
    top_width    = 40   # shorter base
    height       = 40   # height of the trapezoid
    thickness    = 5    # extrusion thickness

    # Half-widths for symmetry
    bw = bottom_width / 2
    tw = top_width    / 2

    # Vertices of the isosceles trapezoid (counter-clockwise)
    pts = [
        (-bw,  0),
        ( bw,  0),
        ( tw,  height),
        (-tw,  height),
    ]

    result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(thickness)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00520570/gpt_generated.stl")