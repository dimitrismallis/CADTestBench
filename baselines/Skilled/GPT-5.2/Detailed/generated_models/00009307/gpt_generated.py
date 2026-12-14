
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt; CadQuery uses mm by default) ---
    table_L = 1.5
    table_W = 0.32143
    table_H = 0.064286

    leg_L = 0.064286   # along X
    leg_W = 0.32143    # along Y
    leg_H = 0.47129    # along Z

    # Leg placement: ~1/3 of table length from each end (to leg center)
    x_offset = table_L / 2 - table_L / 3  # = table_L/6

    # --- Table top (centered on origin, +Z up) ---
    top = cq.Workplane("XY").box(table_L, table_W, table_H, centered=(True, True, False))

    # --- Legs: create from XY plane and place under the top ---
    # Put legs so their top touches underside of tabletop (z=0 plane),
    # since tabletop starts at z=0 and extends to +table_H.
    legs = (
        cq.Workplane("XY")
        .pushPoints([(-x_offset, 0), (x_offset, 0)])
        .box(leg_L, leg_W, leg_H, centered=(True, True, False))
        .translate((0, 0, -leg_H))  # move legs down so their top is at z=0
    )

    # --- Combine ---
    final_result = top.union(legs)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00009307/gpt_generated.stl")