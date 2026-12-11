
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Isosceles trapezium dimensions
    bottom_width = 60   # longer base
    top_width    = 30   # shorter base
    height       = 40   # height of the trapezoid cross-section
    length       = 200  # extrusion length (the "long" dimension)

    # Compute the four vertices of the isosceles trapezium centred at origin
    half_b = bottom_width / 2
    half_t = top_width / 2

    # Vertices listed in order (bottom-left, bottom-right, top-right, top-left)
    pts = [
        (-half_b, 0),
        ( half_b, 0),
        ( half_t, height),
        (-half_t, height),
    ]

    result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(length)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00998283/gpt_generated.stl")