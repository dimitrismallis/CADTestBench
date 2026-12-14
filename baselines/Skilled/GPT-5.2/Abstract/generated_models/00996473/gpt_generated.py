
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    length = 120.0   # long dimension (X)
    width  = 30.0    # short dimension (Y)
    thick  = 6.0     # small extrusion (Z)

    hole_d = 4.0
    tri_side = 18.0  # spacing for triangular hole pattern

    # Equilateral triangle point set (centered about origin)
    h = (math.sqrt(3) / 2.0) * tri_side
    pts = [
        (-tri_side / 2.0, -h / 3.0),
        ( tri_side / 2.0, -h / 3.0),
        (0.0,              2.0 * h / 3.0),
    ]

    # --- Model ---
    base = cq.Workplane("XY").rect(length, width).extrude(thick)

    final_result = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .pushPoints(pts)
        .hole(hole_d)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00996473/gpt_generated.stl")