
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    outer_len = 60.0   # X
    outer_wid = 30.0   # Y
    height    = 25.0   # Z (short)
    wall      = 3.0    # wall thickness

    # --- Model: rectangular tube (pipe) ---
    outer = cq.Workplane("XY").box(outer_len, outer_wid, height, centered=True)

    inner_len = outer_len - 2 * wall
    inner_wid = outer_wid - 2 * wall
    if inner_len <= 0 or inner_wid <= 0:
        raise ValueError("Wall thickness too large for given outer dimensions.")

    inner = cq.Workplane("XY").box(inner_len, inner_wid, height + 2.0, centered=True)

    final_result = outer.cut(inner)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00670256/gpt_generated.stl")