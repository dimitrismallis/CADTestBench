
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    cyl_h = 0.468766
    cyl_d = 1.31858
    cyl_r = cyl_d / 2.0

    box_l = 1.5
    box_w = 0.1875
    box_h = 0.075

    # --- Build cylinder (centered on XY, Z up) ---
    cyl = cq.Workplane("XY").cylinder(cyl_h, cyl_r, centered=(True, True, False))

    # --- Build rectangular prism and place it on top of cylinder ---
    # Make box start at Z=0 then translate so its bottom sits at Z=cyl_h
    box = (
        cq.Workplane("XY")
        .box(box_l, box_w, box_h, centered=(True, True, False))
        .translate((0, 0, cyl_h))
    )

    # --- Combine ---
    final_result = cyl.union(box)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00019015/gpt_generated.stl")