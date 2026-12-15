
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    diameter = 0.374906
    height = 0.1875

    r = diameter / 2.0
    circle_center = (diameter / 2.0, diameter * 2.0 - 0.187124)

    poly_pts = [
        (0.0, 0.0),
        (0.0, diameter),
        ((diameter * 0.7) + 0.01883 - 0.0001, diameter),
    ]

    # --- 2D heart profile: union of a circle and a custom polygon ---
    circle_wp = cq.Workplane("XY").center(circle_center[0], circle_center[1]).circle(r)
    poly_wp = cq.Workplane("XY").polyline(poly_pts).close()

    heart_2d = circle_wp.union(poly_wp)

    # --- Extrude to 3D and center vertically (about Z=0) ---
    final_result = heart_2d.extrude(height).translate((0, 0, -height / 2.0))

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00857821/gpt_generated.stl")