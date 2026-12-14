
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as given)
    table_len = 1.5
    table_wid = 0.32143
    table_thk = 0.064286

    leg_len = 0.064286
    leg_wid = 0.32143
    leg_h = 0.47129

    # Leg placement: each leg is ~1/3 of table length from its respective end.
    # Place leg centers along X so that the leg's nearer face sits at (end + table_len/3).
    offset_from_end = table_len / 3.0
    x_left_center = (-table_len / 2.0) + offset_from_end + (leg_len / 2.0)
    x_right_center = (table_len / 2.0) - offset_from_end - (leg_len / 2.0)

    # Tabletop centered at origin; thickness along Z
    tabletop = cq.Workplane("XY").box(table_len, table_wid, table_thk)

    # Legs: full width in Y, height in Z; locate them under the tabletop
    z_leg_center = -(table_thk / 2.0) - (leg_h / 2.0)

    left_leg = (
        cq.Workplane("XY")
        .center(x_left_center, 0)
        .box(leg_len, leg_wid, leg_h)
        .translate((0, 0, z_leg_center))
    )

    right_leg = (
        cq.Workplane("XY")
        .center(x_right_center, 0)
        .box(leg_len, leg_wid, leg_h)
        .translate((0, 0, z_leg_center))
    )

    final_result = tabletop.union(left_leg).union(right_leg)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00009307/gpt_generated.stl")