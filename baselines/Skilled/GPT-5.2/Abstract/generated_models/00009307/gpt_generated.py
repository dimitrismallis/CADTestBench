
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    table_length = 900.0   # X
    table_width  = 500.0   # Y
    table_thk    = 30.0    # Z

    leg_length = table_length / 3.0  # along X
    leg_inset_y = 40.0               # inset from front/back edges
    leg_width = table_width - 2 * leg_inset_y  # along Y
    leg_height = 720.0               # along Z (downwards from underside)

    # --- Table top (surface) ---
    top = cq.Workplane("XY").box(table_length, table_width, table_thk, centered=True)

    # --- Legs: same extrusion amount as table width (i.e., same Y thickness as top) ---
    # Place legs on the underside of the table, attached to left and right sides.
    z0 = -table_thk / 2.0  # underside of top in world Z

    left_leg = (
        cq.Workplane("XY")
        .center(-table_length / 2.0 + leg_length / 2.0, 0)
        .rect(leg_length, leg_width)
        .extrude(-leg_height)  # downwards
        .translate((0, 0, z0))
    )

    right_leg = (
        cq.Workplane("XY")
        .center(table_length / 2.0 - leg_length / 2.0, 0)
        .rect(leg_length, leg_width)
        .extrude(-leg_height)  # downwards
        .translate((0, 0, z0))
    )

    final_result = top.union(left_leg).union(right_leg)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00009307/gpt_generated.stl")