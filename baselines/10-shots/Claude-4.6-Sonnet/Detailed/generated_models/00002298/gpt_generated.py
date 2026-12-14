
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions of the main rectangular prism
    length = 0.75
    width = 0.28043
    height = 0.02045

    # Dimensions of the cut-out
    cut_length = 0.318403
    cut_width = 0.157741

    # The cut-out is centered along the length and offset above midpoint of width
    # offset of 0.021963 units above the midpoint
    cut_offset_y = 0.021963

    # Create the main rectangular prism centered at origin
    main_box = (
        cq.Workplane("XY")
        .box(length, width, height)
    )

    # Create the cut-out
    # Centered along length (x=0), offset in y by cut_offset_y from center
    # The cut goes through the full height
    cut_out = (
        cq.Workplane("XY")
        .center(0, cut_offset_y)
        .box(cut_length, cut_width, height * 2)  # slightly taller to ensure full cut
    )

    # Subtract the cut-out from the main box
    result = main_box.cut(cut_out)

    # Rotate by -90 degrees around the x-axis
    result = result.rotate((0, 0, 0), (1, 0, 0), -90)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00002298/gpt_generated.stl")