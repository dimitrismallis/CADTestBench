
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    cyl_d = 30.0          # short, wide cylinder diameter
    cyl_h = 12.0          # short height

    block_len = 45.0      # longer than cylinder diameter
    block_w = 10.0        # narrow
    block_h = 6.0         # very short (height)

    # How far the block is shifted so it "comes from one sector" of the curved surface
    # (i.e., it is not centered on the cylinder; it starts near the cylinder's side)
    side_offset = cyl_d / 2.0 - block_w / 2.0  # makes the block tangent-ish to the cylinder side

    # --- Base cylinder ---
    base = cq.Workplane("XY").circle(cyl_d / 2.0).extrude(cyl_h)

    # --- Rectangular block on top, offset toward one side (a "sector" of the curved surface) ---
    # Place the block on the top face, centered in X (length direction), but shifted in +Y
    # so it emerges from one side of the cylinder.
    block = (
        cq.Workplane("XY")
        .workplane(offset=cyl_h)
        .center(0, side_offset)
        .rect(block_len, block_w)
        .extrude(block_h)
    )

    final_result = base.union(block)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00689273/gpt_generated.stl")