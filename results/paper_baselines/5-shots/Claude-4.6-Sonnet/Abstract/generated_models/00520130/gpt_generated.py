
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Main square dimensions
    square_size = 50  # 50mm x 50mm square
    square_height = 20  # extrude 20mm in +Z direction

    # Side rectangle dimensions
    rect_width = square_size / 5  # 1/5th of the square's width = 10mm
    rect_length = square_size     # same length as the square = 50mm
    rect_height = square_height   # same extrusion extent

    # Create the main square extruded in +Z direction
    main_box = (
        cq.Workplane("XY")
        .rect(square_size, square_size)
        .extrude(square_height)
    )

    # Create the left rectangle
    # The main square spans from -25 to +25 in X.
    # The left rectangle should be attached to the left side (x = -25),
    # extending further left, so its center is at x = -25 - rect_width/2
    left_rect_center_x = -(square_size / 2) - (rect_width / 2)

    left_rect = (
        cq.Workplane("XY")
        .center(left_rect_center_x, 0)
        .rect(rect_width, rect_length)
        .extrude(-rect_height)  # extrude in -Z direction (opposite to main square)
    )

    # Create the right rectangle
    # The right rectangle should be attached to the right side (x = +25),
    # extending further right, so its center is at x = +25 + rect_width/2
    right_rect_center_x = (square_size / 2) + (rect_width / 2)

    right_rect = (
        cq.Workplane("XY")
        .center(right_rect_center_x, 0)
        .rect(rect_width, rect_length)
        .extrude(-rect_height)  # extrude in -Z direction (opposite to main square)
    )

    # Combine all parts
    result = main_box.union(left_rect).union(right_rect)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00520130/gpt_generated.stl")