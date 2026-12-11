
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    base_L = 0.75
    base_W = 0.75
    base_H = 0.00195

    tab_L = 0.281257
    tab_W = 0.0625
    tab_H = base_H  # same thickness so it "connects" as one plate

    # Base plate centered on origin
    base = cq.Workplane("XY").box(base_L, base_W, base_H, centered=True)

    # Position the smaller rectangle so its left edge touches the base's right edge,
    # and it is centered at Y = +base_W/4 (i.e., starts halfway up the base height in Y).
    # (Interpreting "height" in the prompt as the rectangle's vertical dimension in the XY plane.)
    tab_center_x = (base_L / 2.0) + (tab_L / 2.0)
    tab_center_y = base_W / 4.0
    tab = (
        cq.Workplane("XY")
        .center(tab_center_x, tab_center_y)
        .box(tab_L, tab_W, tab_H, centered=True)
    )

    final_result = base.union(tab)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00000960/gpt_generated.stl")