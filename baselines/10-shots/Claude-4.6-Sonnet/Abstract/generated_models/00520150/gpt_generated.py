
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define the "L" shape using a 2D polyline and extrude it
    # L-shape dimensions:
    #   Total height: 80mm
    #   Total width:  60mm
    #   Thickness of arms: 20mm
    #   Extrusion depth: 10mm

    l_shape_points = [
        (0,  0),   # bottom-left
        (60, 0),   # bottom-right
        (60, 20),  # inner bottom-right
        (20, 20),  # inner corner
        (20, 80),  # top-left of vertical arm
        (0,  80),  # top-left
        (0,  0),   # close back to start
    ]

    result = (
        cq.Workplane("XY")
        .polyline(l_shape_points)
        .close()
        .extrude(10)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00520150/gpt_generated.stl")