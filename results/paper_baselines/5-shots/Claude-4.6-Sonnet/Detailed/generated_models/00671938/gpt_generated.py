
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    height = 0.75
    diameter = 0.419231
    radius = diameter / 2

    # First cylinder centered at (-0.09259, -0.022198)
    cyl1 = (
        cq.Workplane("XY")
        .center(-0.09259, -0.022198)
        .circle(radius)
        .extrude(height)
        .translate((0, 0, height / 2))
    )

    # Second cylinder centered at (0.082574, 0.01872)
    cyl2 = (
        cq.Workplane("XY")
        .center(0.082574, 0.01872)
        .circle(radius)
        .extrude(height)
        .translate((0, 0, height / 2))
    )

    # Union of the two overlapping cylinders
    result = cyl1.union(cyl2)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00671938/gpt_generated.stl")