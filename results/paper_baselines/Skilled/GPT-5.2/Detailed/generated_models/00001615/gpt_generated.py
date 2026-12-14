
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    cyl_h = 1.5
    cyl_d = 0.6
    cyl_r = cyl_d / 2.0

    cut_len = 0.235          # along X
    cut_w   = cyl_d          # along Y
    cut_h   = 0.292          # along Z (down from top)

    # --- Base cylinder (axis along +Z) ---
    base = cq.Workplane("XY").cylinder(cyl_h, cyl_r)

    # --- Rectangular cut from the top center, extending downward ---
    # Create a box whose top face is flush with the cylinder top face (Z = +cyl_h/2),
    # centered in X/Y at the cylinder center.
    cut_box = (
        cq.Workplane("XY", origin=(0, 0, cyl_h / 2.0 - cut_h / 2.0))
        .box(cut_len, cut_w, cut_h, centered=True)
    )

    final_result = base.cut(cut_box)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00001615/gpt_generated.stl")