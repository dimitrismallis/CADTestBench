
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Trapezoid parameters
    bottom_width = 80.0   # longer base
    top_width    = 40.0   # shorter base (centred above bottom)
    height_2d    = 50.0   # height of the trapezium face
    depth        = 30.0   # extrusion depth (prism thickness)

    # Vertices of the regular (isosceles) trapezium, centred at origin
    half_b = bottom_width / 2.0
    half_t = top_width    / 2.0
    h      = height_2d

    # Bottom-left, bottom-right, top-right, top-left  (counter-clockwise)
    pts = [
        (-half_b, 0),
        ( half_b, 0),
        ( half_t, h),
        (-half_t, h),
    ]

    result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00985494/gpt_generated.stl")