
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Base rectangle dimensions
    rect_length = 1.5
    rect_width = 0.55102
    rect_height = 0.08347

    # Right square dimensions
    right_sq = 0.438776
    right_height = 0.280162

    # Left square dimensions
    left_sq = 0.331633
    left_height = 0.127551

    # Create the base extruded rectangle centered at origin
    base = (
        cq.Workplane("XY")
        .box(rect_length, rect_width, rect_height, centered=True)
    )

    # The rectangle spans from x = -rect_length/2 to x = +rect_length/2
    # Right square: connected to the right edge (x = +rect_length/2)
    # Center of right square in x: rect_length/2 + right_sq/2
    right_x = rect_length / 2 + right_sq / 2
    right_z = right_height / 2  # centered in Z

    right_square = (
        cq.Workplane("XY")
        .center(right_x, 0)
        .box(right_sq, right_sq, right_height, centered=True)
    )

    # Left square: connected to the left edge (x = -rect_length/2)
    # Center of left square in x: -rect_length/2 - left_sq/2
    left_x = -(rect_length / 2 + left_sq / 2)
    left_z = left_height / 2  # centered in Z

    left_square = (
        cq.Workplane("XY")
        .center(left_x, 0)
        .box(left_sq, left_sq, left_height, centered=True)
    )

    # Combine all parts
    result = base.union(right_square).union(left_square)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00009529/gpt_generated.stl")