
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    top_L = 1.20302
    top_W = 0.55872
    top_H = 0.020134

    leg_S = 0.060403  # square side length (X and Y)
    leg_H = 0.75

    # --- Table top (centered on origin, Z up) ---
    top = cq.Workplane("XY").box(top_L, top_W, top_H, centered=True)

    # --- Legs ---
    # Place legs so their top faces touch the bottom face of the tabletop.
    # Tabletop spans Z = [-top_H/2, +top_H/2]
    # Legs span Z = [-(top_H/2 + leg_H), -top_H/2] when centered at z = -(top_H/2 + leg_H/2)
    leg_center_z = -(top_H / 2.0 + leg_H / 2.0)

    # Corner offsets for leg centers (inset by half leg size so they sit at corners)
    x_off = top_L / 2.0 - leg_S / 2.0
    y_off = top_W / 2.0 - leg_S / 2.0

    leg_positions = [
        ( x_off,  y_off),
        ( x_off, -y_off),
        (-x_off,  y_off),
        (-x_off, -y_off),
    ]

    legs = (
        cq.Workplane("XY")
        .pushPoints(leg_positions)
        .box(leg_S, leg_S, leg_H, centered=True)
        .translate((0, 0, leg_center_z))
    )

    # --- Combine ---
    final_result = top.union(legs)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00001817/gpt_generated.stl")