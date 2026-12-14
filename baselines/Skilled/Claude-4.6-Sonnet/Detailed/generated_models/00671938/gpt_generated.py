
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    height = 0.75
    diameter = 0.419231
    radius = diameter / 2

    # Position of the two cylinders
    pos1 = (-0.09259, -0.022198)
    pos2 = (0.082574, 0.01872)

    # Create the first cylinder sketch and extrude
    cyl1 = (
        cq.Workplane("XY", origin=(0, 0, height / 2))
        .circle(radius)
        .extrude(height, both=True)
        .translate((pos1[0], pos1[1], 0))
    )

    # Create the second cylinder sketch and extrude
    cyl2 = (
        cq.Workplane("XY", origin=(0, 0, height / 2))
        .circle(radius)
        .extrude(height, both=True)
        .translate((pos2[0], pos2[1], 0))
    )

    # Union the two overlapping cylinders
    final_result = cyl1.union(cyl2)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00671938/gpt_generated.stl")