
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    length = 0.668421
    width = 0.334211
    height = 0.668421
    diameter = 0.2625
    radius = diameter / 2

    # Create the base rectangle
    base = (
        cq.Workplane("XY")
        .box(length, width, height)
    )

    # The top-right corner of the rectangle (centered at origin):
    # x = +length/2, y = +width/2
    corner_x = length / 2
    corner_y = width / 2

    # Create a cylinder at the top-right corner to cut out the quadrant
    cutter = (
        cq.Workplane("XY")
        .center(corner_x, corner_y)
        .circle(radius)
        .extrude(height)
    )

    result = base.cut(cutter)
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00685823/gpt_generated.stl")