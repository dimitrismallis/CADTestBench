
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    # Base rectangle
    rect_length = 1.5
    rect_width = 0.55102
    rect_height = 0.08347

    # Right square (larger)
    right_sq = 0.438776
    right_height = 0.280162

    # Left square (smaller) - surface area 75% smaller than right
    left_sq = 0.331633
    left_height = 0.127551

    # --- Base Rectangle ---
    # Centered at origin, extends from -rect_length/2 to +rect_length/2 in X
    base = cq.Workplane("XY").rect(rect_length, rect_width).extrude(rect_height)

    # --- Right Square ---
    # The right square connects to the right edge of the rectangle
    # Right edge of rectangle is at x = rect_length / 2
    # Right square center in X: rect_length/2 + right_sq/2
    right_cx = rect_length / 2.0 + right_sq / 2.0
    right_cy = 0.0
    right_cz = right_height / 2.0  # centered in Z

    right_square = (
        cq.Workplane("XY")
        .center(right_cx, right_cy)
        .rect(right_sq, right_sq)
        .extrude(right_height)
    )

    # --- Left Square ---
    # The left square connects to the left edge of the rectangle
    # Left edge of rectangle is at x = -rect_length / 2
    # Left square center in X: -rect_length/2 - left_sq/2
    left_cx = -rect_length / 2.0 - left_sq / 2.0
    left_cy = 0.0
    left_cz = left_height / 2.0  # centered in Z

    left_square = (
        cq.Workplane("XY")
        .center(left_cx, left_cy)
        .rect(left_sq, left_sq)
        .extrude(left_height)
    )

    # --- Combine all parts ---
    final_result = base.union(right_square).union(left_square)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00009529/gpt_generated.stl")