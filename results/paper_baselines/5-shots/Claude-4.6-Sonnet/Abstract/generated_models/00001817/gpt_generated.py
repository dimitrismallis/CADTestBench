
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Table dimensions
    table_length = 120
    table_width = 80
    table_thickness = 5

    # Leg dimensions
    leg_size = 8
    leg_height = 60

    # Create the tabletop
    tabletop = (
        cq.Workplane("XY")
        .box(table_length, table_width, table_thickness)
    )

    # Margin from center to leg center positions
    x_offset = (table_length / 2) - (leg_size / 2)
    y_offset = (table_width / 2) - (leg_size / 2)

    # Define the four corner positions
    leg_positions = [
        ( x_offset,  y_offset),
        (-x_offset,  y_offset),
        ( x_offset, -y_offset),
        (-x_offset, -y_offset),
    ]

    # Start with the tabletop and add each leg
    result = tabletop
    for (x, y) in leg_positions:
        leg = (
            cq.Workplane("XY")
            .transformed(offset=cq.Vector(x, y, -(table_thickness / 2 + leg_height / 2)))
            .box(leg_size, leg_size, leg_height)
        )
        result = result.union(leg)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00001817/gpt_generated.stl")