
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    bottom_length = 0.628103
    top_length    = 0.240157
    height        = 0.722001
    top_offset_x  = 0.009237   # top edge shifted right relative to bottom center
    extrude_depth = 0.011084
    translate_x   = -0.018474  # final translation to the left

    # --- Trapezoid vertices (centered on bottom edge at origin) ---
    # Bottom edge centered at x=0
    bx0 = -bottom_length / 2.0
    bx1 =  bottom_length / 2.0
    by  = 0.0

    # Top edge centered at x = top_offset_x
    tx0 = top_offset_x - top_length / 2.0
    tx1 = top_offset_x + top_length / 2.0
    ty  = height

    # Define vertices in order (counter-clockwise)
    # Bottom-left -> Bottom-right -> Top-right -> Top-left
    pts = [
        (bx0, by),
        (bx1, by),
        (tx1, ty),
        (tx0, ty),
    ]

    # --- Build the trapezoid sketch and extrude ---
    result = (
        cq.Workplane("XY")
        .moveTo(pts[0][0], pts[0][1])
        .lineTo(pts[1][0], pts[1][1])
        .lineTo(pts[2][0], pts[2][1])
        .lineTo(pts[3][0], pts[3][1])
        .close()
        .extrude(extrude_depth)
    )

    # --- Translate the result to the left ---
    result = result.translate((translate_x, 0, 0))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00999141/gpt_generated.stl")