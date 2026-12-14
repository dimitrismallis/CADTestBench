
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    # Rectangle dimensions: length ~ 3x width
    rect_width  = 30.0   # along X
    rect_length = 90.0   # along Y (3x width)
    rect_height = 10.0   # extrusion height

    # The rectangle's top surface area = rect_width * rect_length = 30 * 90 = 2700 mm²

    # Right square: surface area smaller than rectangle (2700 mm²)
    # Let's pick right square side = 40 mm → area = 1600 mm² < 2700 mm²
    right_sq_side   = 40.0
    right_sq_height = 20.0   # extruded by 2x the smaller square

    # Left square: 75% smaller surface area than right square
    # left_area = right_area * (1 - 0.75) = 1600 * 0.25 = 400 mm²
    # left_side = sqrt(400) = 20 mm
    left_sq_side   = math.sqrt(right_sq_side ** 2 * 0.25)  # = 20.0 mm
    left_sq_height = right_sq_height / 2.0                  # = 10.0 mm (half of right)

    # --- Build the central rectangle ---
    # Centered at origin, extends along Y, width along X
    rectangle = (
        cq.Workplane("XY")
        .rect(rect_width, rect_length)
        .extrude(rect_height)
    )

    # --- Build the right square ---
    # Right edge of rectangle is at x = +rect_width/2
    # Right square should be connected to this edge:
    # Center of right square in X = rect_width/2 + right_sq_side/2
    right_cx = rect_width / 2.0 + right_sq_side / 2.0
    right_cy = 0.0

    right_square = (
        cq.Workplane("XY")
        .center(right_cx, right_cy)
        .rect(right_sq_side, right_sq_side)
        .extrude(right_sq_height)
    )

    # --- Build the left square ---
    # Left edge of rectangle is at x = -rect_width/2
    # Left square should be connected to this edge:
    # Center of left square in X = -(rect_width/2 + left_sq_side/2)
    left_cx = -(rect_width / 2.0 + left_sq_side / 2.0)
    left_cy = 0.0

    left_square = (
        cq.Workplane("XY")
        .center(left_cx, left_cy)
        .rect(left_sq_side, left_sq_side)
        .extrude(left_sq_height)
    )

    # --- Combine all parts ---
    final_result = (
        rectangle
        .union(right_square)
        .union(left_square)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00009529/gpt_generated.stl")