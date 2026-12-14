
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    table_length = 900.0   # X direction
    table_width  = 500.0   # Y direction
    table_thk    = 30.0    # Z thickness (extrude amount)

    leg_length = table_length / 3.0   # along X, ~1/3 of table length
    leg_width  = 80.0                 # along Y
    leg_height = 720.0                # along Z (down from underside)

    # --- Table top (surface) ---
    table_top = cq.Workplane("XY").box(table_length, table_width, table_thk)

    # Z location of leg centers: start at underside of tabletop and extend downward
    z_leg_center = -table_thk / 2.0 - leg_height / 2.0

    # X locations: connect to left and right sides of the table
    x_left_center  = -table_length / 2.0 + leg_length / 2.0
    x_right_center =  table_length / 2.0 - leg_length / 2.0

    # --- Legs (extruded by same amount as table in Y direction -> leg_width) ---
    left_leg = (
        cq.Workplane("XY")
        .center(x_left_center, 0)
        .box(leg_length, leg_width, leg_height)
        .translate((0, 0, z_leg_center))
    )

    right_leg = (
        cq.Workplane("XY")
        .center(x_right_center, 0)
        .box(leg_length, leg_width, leg_height)
        .translate((0, 0, z_leg_center))
    )

    final_result = table_top.union(left_leg).union(right_leg)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00009307/gpt_generated.stl")