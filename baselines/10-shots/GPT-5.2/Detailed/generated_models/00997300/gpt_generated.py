
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    cyl_h = 0.375
    cyl_d = 1.5

    center_hole_d = 0.1875

    small_hole_d = 0.1125
    small_hole_r_offset = 0.24375

    # Base cylinder
    result = (
        cq.Workplane("XY")
        .circle(cyl_d / 2.0)
        .extrude(cyl_h)
    )

    # Through holes from top face
    result = (
        result
        .faces(">Z").workplane()
        .hole(center_hole_d)
    )

    # Three holes in an equilateral triangular pattern at radius = small_hole_r_offset
    angles_deg = [0.0, 120.0, 240.0]
    pts = [
        (small_hole_r_offset * math.cos(math.radians(a)),
         small_hole_r_offset * math.sin(math.radians(a)))
        for a in angles_deg
    ]

    result = (
        result
        .faces(">Z").workplane()
        .pushPoints(pts)
        .hole(small_hole_d)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00997300/gpt_generated.stl")