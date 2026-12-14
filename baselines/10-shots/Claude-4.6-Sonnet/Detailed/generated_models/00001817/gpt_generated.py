
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Table top dimensions
    top_length = 1.20302
    top_width = 0.55872
    top_height = 0.020134

    # Leg dimensions
    leg_size = 0.060403
    leg_height = 0.75

    # Create the table top centered at origin, sitting on XY plane
    table_top = (
        cq.Workplane("XY")
        .box(top_length, top_width, top_height, centered=(True, True, False))
    )

    # Calculate leg positions (corners of the table top)
    # Legs are positioned at corners, inset by half leg size from the edges
    x_offset = top_length / 2 - leg_size / 2
    y_offset = top_width / 2 - leg_size / 2

    corner_positions = [
        ( x_offset,  y_offset),
        (-x_offset,  y_offset),
        ( x_offset, -y_offset),
        (-x_offset, -y_offset),
    ]

    # Create legs hanging down from the bottom of the table top
    # Table top bottom is at Z=0, legs extend downward from Z=0 to Z=-leg_height
    legs = cq.Workplane("XY")
    for (x, y) in corner_positions:
        leg = (
            cq.Workplane("XY")
            .transformed(offset=cq.Vector(x, y, -leg_height))
            .box(leg_size, leg_size, leg_height, centered=(True, True, False))
        )
        legs = legs.union(leg)

    # Combine table top and legs
    result = table_top.union(legs)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00001817/gpt_generated.stl")