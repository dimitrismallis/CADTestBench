
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define dimensions of the original rectangular prism
    length = 100  # along X axis
    width  = 20   # along Y axis
    height = 40   # along Z axis

    # Dimensions of the cutout
    cut_length = length / 4   # 1/4th the length
    cut_width  = width        # same width
    cut_height = height * 3/4 # 3/4th the height

    # Create the main rectangular prism, centered at origin
    main = (
        cq.Workplane("XY")
        .box(length, width, height)
    )

    # The cutout is taken from the RIGHT side (positive X direction).
    # The main box spans X from -length/2 to +length/2.
    # We want the cutout to sit flush with the right face and extend inward.
    # Cutout center X: right edge minus half the cut length
    cut_x = (length / 2) - (cut_length / 2)

    # Align the cutout to the bottom of the main box (Z from -height/2 upward)
    # Cutout center Z: bottom of main box + half cut height
    cut_z = (-height / 2) + (cut_height / 2)

    # Create the cutout box positioned on the right side, bottom-aligned
    cutout = (
        cq.Workplane("XY")
        .center(cut_x, 0)
        .box(cut_length, cut_width, cut_height)
        .translate((0, 0, cut_z))
    )

    # Subtract the cutout from the main shape
    result = main.cut(cutout)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00031637/gpt_generated.stl")