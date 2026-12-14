
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    base_len = 80.0      # length of the large block (X)
    base_wid = 40.0      # width of the large block (Y)
    step_wid = 24.0      # width of the upper block (Y), smaller than base_wid
    height = 15.0        # extrusion height for each tier (Z)
    hole_d = 12.0        # through-hole diameter

    # Place the upper block at one end along X (positive X end)
    # Upper block has same length as base, but is positioned so it occupies half the base length.
    step_len = base_len / 2.0
    step_center_x = (base_len / 2.0) - (step_len / 2.0)  # centered over the +X half of the base

    # --- Base block ---
    result = (
        cq.Workplane("XY")
        .rect(base_len, base_wid)
        .extrude(height)
    )

    # --- Upper (step) block on top, at one end ---
    result = (
        result
        .faces(">Z").workplane()
        .center(step_center_x, 0)
        .rect(step_len, step_wid)
        .extrude(height)
    )

    # --- Through-hole centered on the upper block (passes through both tiers) ---
    # Hole center is at the center of the upper block in XY.
    result = (
        result
        .faces(">Z").workplane()
        .center(step_center_x, 0)
        .hole(hole_d)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00998843/gpt_generated.stl")