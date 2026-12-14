
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    top_length  = 1.20302   # X dimension of table top
    top_width   = 0.55872   # Y dimension of table top
    top_height  = 0.020134  # Z dimension (thickness) of table top

    leg_size    = 0.060403  # square cross-section side length
    leg_height  = 0.75      # height of each leg

    # --- Table Top ---
    # Centered at origin; top face at z = top_height/2, bottom face at z = -top_height/2
    table_top = cq.Workplane("XY").box(top_length, top_width, top_height)

    # --- Leg corner positions ---
    # Legs sit below the table top (bottom of table top at z = -top_height/2)
    # Leg centers in X: ±(top_length/2 - leg_size/2)
    # Leg centers in Y: ±(top_width/2  - leg_size/2)
    # Leg center in Z:  -top_height/2 - leg_height/2

    half_l = top_length / 2 - leg_size / 2
    half_w = top_width  / 2 - leg_size / 2
    leg_z  = -top_height / 2 - leg_height / 2

    leg_positions = [
        ( half_l,  half_w, leg_z),
        (-half_l,  half_w, leg_z),
        ( half_l, -half_w, leg_z),
        (-half_l, -half_w, leg_z),
    ]

    # --- Build legs and union with table top ---
    result = table_top
    for (x, y, z) in leg_positions:
        leg = (
            cq.Workplane("XY")
            .center(x, y)
            .box(leg_size, leg_size, leg_height, centered=True)
            .translate((0, 0, z))
        )
        result = result.union(leg)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00001817/gpt_generated.stl")