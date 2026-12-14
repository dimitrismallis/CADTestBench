
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    base = 1.04094
    height = 0.465517
    extrude_depth = 0.75

    # Define the right triangle vertices
    # Right angle at origin, base along X axis, height along Y axis
    points = [
        (0, 0),
        (base, 0),
        (0, height),
    ]

    result = (
        cq.Workplane("XY")
        .moveTo(points[0][0], points[0][1])
        .lineTo(points[1][0], points[1][1])
        .lineTo(points[2][0], points[2][1])
        .close()
        .extrude(extrude_depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00006136/gpt_generated.stl")