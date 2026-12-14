
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    length = 0.668421   # X size
    width  = 0.334211   # Y size
    height = 0.668421   # Z extrusion

    circle_d = 0.2625   # 70% of 0.375
    circle_r = circle_d / 2.0

    # Place the rectangle with its lower-left corner at (0,0),
    # so the top-right corner is at (length, width).
    base = cq.Workplane("XY").rect(length, width, centered=False)

    # Cut a quarter-circle from the top-right corner by placing the circle
    # center exactly at that corner and subtracting it from the rectangle.
    profile = (
        base
        .moveTo(length, width)
        .circle(circle_r)
        .cutThruAll()
    )

    # Extrude to 3D
    final_result = profile.extrude(height)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00685823/gpt_generated.stl")