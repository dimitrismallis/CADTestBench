
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    L = 1.05964
    W = 0.56859
    H = 0.26362

    cut_L = L / 4.0                 # 0.26491 (note: exact quarter of L)
    cut_W = W                       # same as original width
    cut_H = H * 3.0 / 4.0           # 0.197715 (note: exact 3/4 of H)

    # --- Base solid (centered at origin) ---
    base = cq.Workplane("XY").box(L, W, H, centered=True)

    # --- Cut-out from the right side (+X), spanning full width, starting at bottom ---
    # Place the cut box so its right face is flush with the base's right face,
    # and its bottom face is flush with the base's bottom face.
    cut = (
        cq.Workplane("XY")
        .box(cut_L, cut_W, cut_H, centered=True)
        .translate((L/2.0 - cut_L/2.0, 0.0, -H/2.0 + cut_H/2.0))
    )

    final_result = base.cut(cut)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00031637/gpt_generated.stl")