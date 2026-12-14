
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    h = 0.375
    od = 1.5
    center_hole_d = 0.1875

    small_hole_d = 0.1125
    bolt_circle_r = 0.24375  # radial offset from center
    n_holes = 3

    # --- Base cylinder ---
    result = cq.Workplane("XY").cylinder(h, od / 2.0)

    # --- Holes (through all) ---
    # Central hole
    result = result.faces(">Z").workplane().hole(center_hole_d)

    # Three holes on a 3x pattern around center (120° apart)
    pts = [
        (bolt_circle_r * math.cos(2 * math.pi * i / n_holes),
         bolt_circle_r * math.sin(2 * math.pi * i / n_holes))
        for i in range(n_holes)
    ]

    result = (
        result
        .faces(">Z").workplane()
        .pushPoints(pts)
        .hole(small_hole_d)
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00997300/gpt_generated.stl")