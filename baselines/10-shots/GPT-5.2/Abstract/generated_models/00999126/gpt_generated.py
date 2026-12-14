
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    h = 20.0                 # base rectangle height
    w = 3.0 * h              # base rectangle width (3x height)
    depth = 5.0              # "small" extrusion depth

    # Cutout sizing
    cutout_height = 0.5 * h  # cutout height
    right_cut_len = 0.25 * w # right cutout length (into the part from the edge)
    left_cut_len = 3.0 * right_cut_len  # left cutout is 3x longer than right

    # --- Build 2D sketch on XY, then extrude ---
    base = cq.Workplane("XY").rect(w, h)

    # Left edge cutout (centered vertically, starting at left edge)
    left_cut = (
        cq.Workplane("XY")
        .center(-w / 2 + left_cut_len / 2, 0)
        .rect(left_cut_len, cutout_height)
    )

    # Right edge cutout (centered vertically, starting at right edge)
    right_cut = (
        cq.Workplane("XY")
        .center(w / 2 - right_cut_len / 2, 0)
        .rect(right_cut_len, cutout_height)
    )

    sketch = base.cut(left_cut).cut(right_cut)

    final_result = sketch.extrude(depth)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00999126/gpt_generated.stl")