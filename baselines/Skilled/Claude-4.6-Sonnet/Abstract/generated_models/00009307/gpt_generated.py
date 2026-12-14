
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    table_length = 120.0   # X direction
    table_width  = 60.0    # Y direction
    table_height = 5.0     # thickness of the tabletop

    leg_length   = table_length / 3.0   # ~40 mm
    leg_width    = table_width          # same depth as table (Y direction)
    leg_height   = 40.0                 # height of legs (Z, downward)
    leg_thickness = table_height        # legs extruded by same amount as table thickness

    # --- Tabletop ---
    # Centered at origin, top face at Z = table_height/2
    tabletop = cq.Workplane("XY").box(table_length, table_width, table_height)

    # --- Left Leg ---
    # Left leg is on the -X side of the table.
    # It spans X from -table_length/2 to -table_length/2 + leg_length
    # and Y from -table_width/2 to +table_width/2 (same width as table)
    # It hangs downward from the bottom face of the tabletop.
    # Bottom face of tabletop is at Z = -table_height/2
    # Leg goes from Z = -table_height/2 down to Z = -table_height/2 - leg_height

    left_leg_cx = -table_length / 2.0 + leg_length / 2.0
    left_leg_cy = 0.0
    left_leg_cz = -table_height / 2.0 - leg_height / 2.0

    left_leg = (
        cq.Workplane("XY")
        .box(leg_length, leg_width, leg_height)
        .translate((left_leg_cx, left_leg_cy, left_leg_cz))
    )

    # --- Right Leg ---
    # Right leg is on the +X side of the table.
    # It spans X from table_length/2 - leg_length to table_length/2

    right_leg_cx = table_length / 2.0 - leg_length / 2.0
    right_leg_cy = 0.0
    right_leg_cz = -table_height / 2.0 - leg_height / 2.0

    right_leg = (
        cq.Workplane("XY")
        .box(leg_length, leg_width, leg_height)
        .translate((right_leg_cx, right_leg_cy, right_leg_cz))
    )

    # --- Combine all parts ---
    final_result = tabletop.union(left_leg).union(right_leg)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00009307/gpt_generated.stl")