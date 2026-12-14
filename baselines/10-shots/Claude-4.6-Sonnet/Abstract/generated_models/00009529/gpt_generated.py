
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Rectangle dimensions: length ~ 3x width
    rect_length = 60  # along X
    rect_width = 20   # along Y
    rect_extrude = 10  # height of rectangle

    # Right square: side length chosen so surface area < rectangle surface area
    # Rectangle surface area = 60 * 20 = 1200 mm²
    # Right square side: 30mm -> area = 900 mm² < 1200 mm² ✓
    right_side = 30
    right_extrude = 20  # extruded by twice the smaller square

    # Left square: surface area 75% smaller than right square
    # left_area = right_area * (1 - 0.75) = 900 * 0.25 = 225 mm²
    # left_side = sqrt(225) = 15mm
    left_side = math.sqrt(right_side ** 2 * 0.25)  # = 15mm
    left_extrude = 10  # half of right_extrude

    # Place rectangle centered at origin
    # Rectangle spans X: -30 to +30, Y: -10 to +10
    rectangle = (
        cq.Workplane("XY")
        .box(rect_length, rect_width, rect_extrude, centered=(True, True, False))
    )

    # Right square: connected to right edge of rectangle (X = +30)
    # Right square centered at X = 30 + right_side/2, Y = 0
    right_square = (
        cq.Workplane("XY")
        .box(right_side, right_side, right_extrude, centered=(True, True, False))
        .translate((rect_length / 2 + right_side / 2, 0, 0))
    )

    # Left square: connected to left edge of rectangle (X = -30)
    # Left square centered at X = -30 - left_side/2, Y = 0
    left_square = (
        cq.Workplane("XY")
        .box(left_side, left_side, left_extrude, centered=(True, True, False))
        .translate((-rect_length / 2 - left_side / 2, 0, 0))
    )

    # Combine all parts
    result = rectangle.union(right_square).union(left_square)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00009529/gpt_generated.stl")