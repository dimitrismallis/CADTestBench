
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    # Base rectangle: length ~ 3x width
    rect_len = 90.0
    rect_wid = 30.0
    rect_h   = 12.0

    # Squares: right is larger; left is 75% smaller in area => left_area = 0.25 * right_area
    # For squares, area scales with side^2 => left_side = 0.5 * right_side
    right_side = 20.0
    left_side  = 0.5 * right_side

    # Extrusions: larger square extruded twice the smaller
    small_h = 8.0
    large_h = 2.0 * small_h

    # --- Build base rectangle (centered on origin) ---
    base = cq.Workplane("XY").box(rect_len, rect_wid, rect_h, centered=True)

    # --- Add right square, connected to right edge of rectangle ---
    # Place its center so its left face coincides with rectangle's right face at x = +rect_len/2
    right_sq = (
        cq.Workplane("XY")
        .box(right_side, right_side, large_h, centered=True)
        .translate((rect_len / 2 + right_side / 2, 0, 0))
    )

    # --- Add left square, connected to left edge of rectangle ---
    # Place its center so its right face coincides with rectangle's left face at x = -rect_len/2
    left_sq = (
        cq.Workplane("XY")
        .box(left_side, left_side, small_h, centered=True)
        .translate((-rect_len / 2 - left_side / 2, 0, 0))
    )

    final_result = base.union(right_sq).union(left_sq)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00009529/gpt_generated.stl")