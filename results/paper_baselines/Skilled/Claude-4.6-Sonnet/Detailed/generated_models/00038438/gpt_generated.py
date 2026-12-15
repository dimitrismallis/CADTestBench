
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Rhombus parameters
    length = 0.375   # full diagonal along X axis
    width  = 0.11438 # full diagonal along Y axis
    height = 0.75    # extrusion height

    # Half-diagonals
    half_length = length / 2.0
    half_width  = width  / 2.0

    # Define the four vertices of the rhombus (diamond shape)
    # Top, Right, Bottom, Left
    points = [
        (0,            half_width),   # top
        (half_length,  0),            # right
        (0,           -half_width),   # bottom
        (-half_length, 0),            # left
    ]

    # Build the rhombus profile and extrude
    final_result = (
        cq.Workplane("XY")
        .moveTo(points[0][0], points[0][1])
        .lineTo(points[1][0], points[1][1])
        .lineTo(points[2][0], points[2][1])
        .lineTo(points[3][0], points[3][1])
        .close()
        .extrude(height)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00038438/gpt_generated.stl")