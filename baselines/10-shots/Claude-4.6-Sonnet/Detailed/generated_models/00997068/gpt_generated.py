
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Base dimensions
    length = 0.74801   # along X
    width  = 0.00875   # along Y
    height = 0.03125   # along Z

    # Cutout dimensions
    cut_length = 0.1625   # along X
    cut_width  = 0.0125   # along Y (into the shape from one side)
    cut_height = height   # full height (through cut)

    # Offset from left edge (along X)
    offset_from_left = 0.01875

    # Create base box centered at origin
    base = (
        cq.Workplane("XY")
        .box(length, width, height)
    )

    # The base box is centered at (0, 0, 0)
    # Left edge is at x = -length/2
    # Cutout center X: left_edge + offset_from_left + cut_length/2
    cut_center_x = -length / 2 + offset_from_left + cut_length / 2

    # Cutout is on the bottom right side — interpret as front face (negative Y side)
    # Cutout center Y: front edge - cut_width/2
    cut_center_y = -width / 2 + cut_width / 2

    # Create the cutout box
    cutout = (
        cq.Workplane("XY")
        .box(cut_length, cut_width, cut_height)
        .translate((cut_center_x, cut_center_y, 0))
    )

    # Subtract cutout from base
    result = base.cut(cutout)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00997068/gpt_generated.stl")