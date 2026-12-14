
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (edit as desired) ---
    length = 120.0   # overall length (X)
    width  = 30.0    # overall width  (Y)
    height = 20.0    # overall height (Z)

    # Cutout dimensions per prompt
    cut_len = length / 4.0
    cut_wid = width
    cut_hgt = height * 3.0 / 4.0

    # Base long rectangular prism, centered at origin
    base = cq.Workplane("XY").box(length, width, height, centered=True)

    # Cutout prism positioned on the right side (+X), sharing full width (Y),
    # and aligned so its bottom sits on the base bottom (so it removes 3/4 height).
    cutout = (
        cq.Workplane("XY")
        .box(cut_len, cut_wid, cut_hgt, centered=True)
        .translate((
            (length / 2.0) - (cut_len / 2.0),  # flush to right face
            0.0,
            -(height / 2.0) + (cut_hgt / 2.0)  # bottom-aligned
        ))
    )

    final_result = base.cut(cutout)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00031637/gpt_generated.stl")