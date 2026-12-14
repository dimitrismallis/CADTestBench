
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    length = 1.5
    width = 1.2
    height = 0.15

    # Large central hole
    large_hole_dia = 0.675

    # Small holes
    small_hole_dia = 0.1968
    small_hole_radius = small_hole_dia / 2

    # The small holes are spaced 0.033 units from the edges of the rectangle
    # They are on the left and right sides of the large central hole
    # X position: from the left/right edge inward by 0.033 + radius
    x_offset = length / 2 - 0.033 - small_hole_radius

    # Create the base rectangular prism
    result = (
        cq.Workplane("XY")
        .box(length, width, height)
    )

    # Cut the large central hole
    result = (
        result
        .faces(">Z").workplane()
        .hole(large_hole_dia)
    )

    # Cut the two smaller holes on left and right
    result = (
        result
        .faces(">Z").workplane()
        .pushPoints([(-x_offset, 0), (x_offset, 0)])
        .hole(small_hole_dia)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00034239/gpt_generated.stl")