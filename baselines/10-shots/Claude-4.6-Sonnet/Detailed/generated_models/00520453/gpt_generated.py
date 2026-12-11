
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    base = 0.95149
    height = 0.15482
    extrude_depth = 0.11183

    # Define the isosceles triangle vertices
    # Base centered on X-axis, apex pointing in +Y direction
    half_base = base / 2.0
    points = [
        (-half_base, 0),
        (half_base, 0),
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

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00520453/gpt_generated.stl")