
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    large_cyl_diameter = 1.5
    large_cyl_radius = large_cyl_diameter / 2  # 0.75
    large_cyl_height = 0.06

    small_cyl_diameter = 0.75
    small_cyl_height = 0.375

    rect_length = 0.21   # along X (width in X direction)
    rect_width = 0.45    # along Y
    padding = 0.12       # padding from edge of large cylinder

    # The rectangle is placed on the right side of the second cylinder.
    # "Right side" means positive X direction.
    # Padding from edge of large cylinder means the right edge of the rectangle
    # is at: large_cyl_radius - padding from the outer edge
    # So the right edge of the rect is at x = large_cyl_radius - padding
    # The rect center x = (large_cyl_radius - padding) - rect_length / 2

    rect_right_edge = large_cyl_radius - padding  # 0.75 - 0.12 = 0.63
    rect_center_x = rect_right_edge - rect_length / 2  # 0.63 - 0.105 = 0.525
    rect_center_y = 0.0  # centered in Y

    # Step 1: Create the large base cylinder
    base = (
        cq.Workplane("XY")
        .circle(large_cyl_radius)
        .extrude(large_cyl_height)
    )

    # Step 2: Create the small center cylinder and union with base
    small_cyl = (
        cq.Workplane("XY")
        .circle(small_cyl_diameter / 2)
        .extrude(small_cyl_height)
    )

    combined = base.union(small_cyl)

    # Step 3: Cut the rectangle from the right side of the first (large) cylinder
    # The rectangle cut goes through the full height of the combined solid
    # Position the rectangle on the top face of the large cylinder
    cut_rect = (
        cq.Workplane("XY")
        .center(rect_center_x, rect_center_y)
        .rect(rect_length, rect_width)
        .extrude(small_cyl_height)  # cut through full height
    )

    final_result = combined.cut(cut_rect)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00520671/gpt_generated.stl")