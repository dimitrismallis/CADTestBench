
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Table dimensions
    table_length = 1.5
    table_width = 0.32143
    table_height = 0.064286

    # Leg dimensions
    leg_length = 0.064286
    leg_width = 0.32143
    leg_height = 0.47129

    # Create the table surface (centered at origin, top face at z = table_height/2)
    table_surface = (
        cq.Workplane("XY")
        .box(table_length, table_width, table_height)
    )

    # The table surface is centered at origin:
    # X range: [-table_length/2, table_length/2]
    # Z range: [-table_height/2, table_height/2]

    # Legs are positioned approximately 1/3 of the table's length from each end
    # Left leg: centered at x = -table_length/2 + table_length/3 = -table_length/6
    # Right leg: centered at x = table_length/2 - table_length/3 = table_length/6

    leg_x_offset = table_length / 3  # distance from center to leg center

    # Legs sit below the table surface
    # Bottom of table surface is at z = -table_height/2
    # Legs extend downward from there, so leg center z = -table_height/2 - leg_height/2
    leg_z_center = -table_height / 2 - leg_height / 2

    # Left leg (negative x side)
    left_leg = (
        cq.Workplane("XY")
        .center(-table_length / 2 + table_length / 3, 0)
        .box(leg_length, leg_width, leg_height)
        .translate((0, 0, leg_z_center))
    )

    # Right leg (positive x side)
    right_leg = (
        cq.Workplane("XY")
        .center(table_length / 2 - table_length / 3, 0)
        .box(leg_length, leg_width, leg_height)
        .translate((0, 0, leg_z_center))
    )

    # Combine all parts
    result = table_surface.union(left_leg).union(right_leg)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00009307/gpt_generated.stl")