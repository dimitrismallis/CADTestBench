
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Table dimensions
    table_length = 120  # X direction
    table_width = 60    # Y direction
    table_thickness = 5  # Z direction

    # Leg dimensions
    leg_length = table_length / 3   # X direction (1/3 of table length)
    leg_width = table_width         # Y direction (same as table width)
    leg_height = 40                 # Z direction (height below table)
    leg_thickness = table_thickness # same extrusion thickness as table

    # Create the table surface (centered at origin)
    table_top = (
        cq.Workplane("XY")
        .box(table_length, table_width, table_thickness)
    )

    # Left leg: connected to the left side of the table
    # Table spans from -table_length/2 to +table_length/2 in X
    # Left leg center X = -table_length/2 + leg_length/2
    left_leg_x = -table_length / 2 + leg_length / 2
    left_leg_z = -table_thickness / 2 - leg_height / 2  # hanging below table top

    left_leg = (
        cq.Workplane("XY")
        .center(left_leg_x, 0)
        .box(leg_length, leg_width, leg_height)
        .translate((0, 0, left_leg_z))
    )

    # Right leg: connected to the right side of the table
    right_leg_x = table_length / 2 - leg_length / 2
    right_leg_z = -table_thickness / 2 - leg_height / 2

    right_leg = (
        cq.Workplane("XY")
        .center(right_leg_x, 0)
        .box(leg_length, leg_width, leg_height)
        .translate((0, 0, right_leg_z))
    )

    # Combine all parts
    result = table_top.union(left_leg).union(right_leg)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00009307/gpt_generated.stl")