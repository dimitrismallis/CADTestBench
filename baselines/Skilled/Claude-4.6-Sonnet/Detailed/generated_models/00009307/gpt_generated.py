
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    table_length = 1.5
    table_width  = 0.32143
    table_height = 0.064286

    leg_length = 0.064286
    leg_width  = 0.32143
    leg_height = 0.47129

    # Each leg is positioned approximately 1/3 of the table's length from each end
    # Left leg center X:  -table_length/2 + table_length/3 + leg_length/2
    # Right leg center X:  table_length/2 - table_length/3 - leg_length/2
    leg_offset_x = table_length / 2 - table_length / 3 - leg_length / 2

    # The tabletop sits at Z = 0 to table_height
    # Legs hang below the tabletop, so their tops are at Z = 0
    # Legs extend downward: Z = -leg_height to 0
    leg_z_center = -(leg_height / 2)

    # --- Tabletop ---
    tabletop = (
        cq.Workplane("XY")
        .box(table_length, table_width, table_height, centered=(True, True, False))
    )

    # --- Left Leg ---
    # Positioned at negative X side (left), 1/3 from the left end
    left_leg = (
        cq.Workplane("XY")
        .center(-leg_offset_x, 0)
        .box(leg_length, leg_width, leg_height, centered=(True, True, False))
        .translate((0, 0, -leg_height))
    )

    # --- Right Leg ---
    # Positioned at positive X side (right), 1/3 from the right end
    right_leg = (
        cq.Workplane("XY")
        .center(leg_offset_x, 0)
        .box(leg_length, leg_width, leg_height, centered=(True, True, False))
        .translate((0, 0, -leg_height))
    )

    # --- Combine all parts ---
    final_result = (
        tabletop
        .union(left_leg)
        .union(right_leg)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00009307/gpt_generated.stl")