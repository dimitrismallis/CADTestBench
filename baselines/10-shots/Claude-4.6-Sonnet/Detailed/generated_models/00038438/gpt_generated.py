
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Rhombus dimensions
    length = 0.375  # full diagonal along X axis
    width = 0.11438  # full diagonal along Y axis
    height = 0.75

    # Half-diagonals
    half_length = length / 2
    half_width = width / 2

    # Define rhombus vertices (diamond shape)
    points = [
        (half_length, 0),   # right
        (0, half_width),    # top
        (-half_length, 0),  # left
        (0, -half_width),   # bottom
    ]

    result = (
        cq.Workplane("XY")
        .polyline(points)
        .close()
        .extrude(height)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00038438/gpt_generated.stl")