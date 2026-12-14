
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define rhombus parameters
    width = 60   # horizontal diagonal (half = 30mm)
    height = 40  # vertical diagonal (half = 20mm)
    extrude_depth = 10  # extrusion depth in mm

    # Define the four vertices of the rhombus
    half_w = width / 2
    half_h = height / 2

    # Rhombus vertices: top, right, bottom, left
    vertices = [
        (0,       half_h),   # top
        (half_w,  0),        # right
        (0,      -half_h),   # bottom
        (-half_w, 0),        # left
    ]

    # Build the rhombus using a closed polyline and extrude
    result = (
        cq.Workplane("XY")
        .polyline(vertices)
        .close()
        .extrude(extrude_depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00038438/gpt_generated.stl")