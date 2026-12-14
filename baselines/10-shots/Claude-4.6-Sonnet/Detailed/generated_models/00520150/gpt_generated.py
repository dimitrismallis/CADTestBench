
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # L-shape dimensions
    total_length = 0.75
    total_width = 0.75
    height = 0.1875
    thickness = 0.25  # thickness of each arm of the L

    # Create the L-shape as a 2D profile using polyline
    # The L is composed of two rectangles:
    # - Vertical arm: thickness x total_width
    # - Horizontal arm: total_length x thickness
    # Points defining the L-shape (counter-clockwise)
    points = [
        (0, 0),
        (total_length, 0),
        (total_length, thickness),
        (thickness, thickness),
        (thickness, total_width),
        (0, total_width),
        (0, 0),
    ]

    result = (
        cq.Workplane("XY")
        .polyline(points)
        .close()
        .extrude(height)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00520150/gpt_generated.stl")