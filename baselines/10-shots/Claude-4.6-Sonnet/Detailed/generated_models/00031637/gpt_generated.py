
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Original dimensions
    length = 1.05964
    width = 0.56859
    height = 0.26362

    # Cut-out dimensions
    cut_length = length / 4       # approximately 0.206758 units (right side)
    cut_height = height * 3 / 4  # approximately 0.186082 units

    # Create the original rectangular prism centered at origin
    base = (
        cq.Workplane("XY")
        .box(length, width, height)
    )

    # The cut-out is on the right side (positive X direction)
    # It has the same width, cut_length in X, and cut_height in Z
    # It should be cut from the bottom or top? 
    # "cut from the right side" with 3/4 height suggests it's cut from the top
    # leaving a step/notch on the right side from the top down 3/4 of the height

    # Position the cut-out box:
    # X center: right edge of original minus half of cut_length
    # X right edge of original = length/2
    # cut_out X center = length/2 - cut_length/2
    cut_x = length / 2 - cut_length / 2

    # Z: cut from the top, so cut_height from the top
    # top of original = height/2
    # cut_out Z center = height/2 - cut_height/2
    cut_z = height / 2 - cut_height / 2

    cut_box = (
        cq.Workplane("XY")
        .box(cut_length, width, cut_height)
        .translate((cut_x, 0, cut_z))
    )

    result = base.cut(cut_box)
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00031637/gpt_generated.stl")