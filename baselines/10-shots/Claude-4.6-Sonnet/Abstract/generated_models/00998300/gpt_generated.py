
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions for the vertical (long) rectangle
    vert_width = 10    # width of vertical arm
    vert_height = 80   # height of vertical arm
    extrude_depth = 5  # extrusion depth (small amount)

    # Dimensions for the horizontal (cross) rectangle
    horiz_length = 40  # length of horizontal arm (~1/2 of vertical, so each side ~20)
    horiz_height = vert_height / 4  # height of horizontal arm (~1/4 of vertical height = 20)

    # The horizontal arm connects closer to the top of the vertical arm
    # Position: center the horizontal arm vertically so its bottom aligns near the top region
    # Vertical arm goes from -vert_height/2 to +vert_height/2 (centered at origin)
    # Place horizontal arm so its center is near the top: offset from center
    # Top of vertical arm is at vert_height/2 = 40
    # Place horizontal arm center at vert_height/2 - horiz_height/2 = 40 - 10 = 30
    horiz_center_y = vert_height / 2 - horiz_height / 2  # = 30

    # Create the vertical rectangle (centered at origin)
    vertical_arm = (
        cq.Workplane("XY")
        .rect(vert_width, vert_height)
        .extrude(extrude_depth)
    )

    # Create the horizontal rectangle
    # Center it at (0, horiz_center_y) in XY plane
    horizontal_arm = (
        cq.Workplane("XY")
        .center(0, horiz_center_y)
        .rect(horiz_length, horiz_height)
        .extrude(extrude_depth)
    )

    # Union the two parts to form the T-shape
    result = vertical_arm.union(horizontal_arm)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00998300/gpt_generated.stl")