
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    length = 0.333015   # X dimension
    width  = 0.908225   # Y dimension
    height = 0.006055   # Z dimension
    cutout_size = 0.090822  # square cutout side length

    # --- Main rectangular box (centered at origin) ---
    result = cq.Workplane("XY").box(length, width, height)

    # --- Corner cutout positions ---
    # Corners are at (±length/2, ±width/2) in XY plane
    half_l = length / 2.0
    half_w = width  / 2.0
    half_c = cutout_size / 2.0

    # Each cutout center is offset inward by half the cutout size from each corner
    corners = [
        ( half_l - half_c,  half_w - half_c),  # top-right
        (-half_l + half_c,  half_w - half_c),  # top-left
        ( half_l - half_c, -half_w + half_c),  # bottom-right
        (-half_l + half_c, -half_w + half_c),  # bottom-left
    ]

    # --- Subtract corner cutouts ---
    for (cx, cy) in corners:
        cutout = (
            cq.Workplane("XY")
            .center(cx, cy)
            .rect(cutout_size, cutout_size)
            .extrude(height)
        )
        result = result.cut(cutout)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00670274/gpt_generated.stl")