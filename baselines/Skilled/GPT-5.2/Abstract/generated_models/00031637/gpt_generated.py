
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    L = 120.0  # length (X)
    W = 30.0   # width  (Y)
    H = 20.0   # height (Z)

    cut_L = L / 4.0
    cut_W = W
    cut_H = 3.0 * H / 4.0

    # --- Base solid: long rectangular prism ---
    base = cq.Workplane("XY").box(L, W, H, centered=True)

    # --- Cutout: from the right side (+X), same width, 1/4 length, 3/4 height ---
    # Place the cut box so its right face is flush with the base's right face.
    cut = (
        cq.Workplane("XY")
        .box(cut_L, cut_W, cut_H, centered=True)
        .translate((L/2.0 - cut_L/2.0, 0, 0))  # align to +X side
    )

    final_result = base.cut(cut)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00031637/gpt_generated.stl")