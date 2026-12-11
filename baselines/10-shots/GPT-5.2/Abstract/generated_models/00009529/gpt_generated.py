
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    # Base rectangle: length ~ 3x width
    rect_w = 30.0
    rect_l = 90.0
    rect_h = 12.0

    # Squares: both smaller surface area than rectangle top face (rect_l * rect_w)
    # Left square area is 75% smaller than right square area => A_left = 0.25 * A_right
    # Choose right square side, then compute left square side.
    right_side = 24.0
    left_side = right_side * 0.5  # since side scales with sqrt(area): sqrt(0.25)=0.5

    # Extrusions: larger square (right) extruded by twice the smaller (left)
    left_h = 8.0
    right_h = 2.0 * left_h

    # --- Build base rectangle (centered on origin) ---
    base = cq.Workplane("XY").box(rect_l, rect_w, rect_h, centered=True)

    # --- Build left square, attached to left edge of rectangle ---
    # Place its center at x = -rect_l/2 - left_side/2 so it touches the rectangle's left face.
    left_sq = (
        cq.Workplane("XY")
        .center(-rect_l / 2.0 - left_side / 2.0, 0)
        .rect(left_side, left_side)
        .extrude(left_h, both=True)  # symmetric about XY for a clean union
    )

    # --- Build right square, attached to right edge of rectangle ---
    right_sq = (
        cq.Workplane("XY")
        .center(rect_l / 2.0 + right_side / 2.0, 0)
        .rect(right_side, right_side)
        .extrude(right_h, both=True)
    )

    final_result = base.union(left_sq).union(right_sq)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00009529/gpt_generated.stl")