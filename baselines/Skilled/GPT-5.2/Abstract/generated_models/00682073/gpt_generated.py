
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    # Base block (original rectangle)
    base_L = 90.0   # larger side (X)
    base_W = 45.0   # smaller side (Y)
    base_H = 20.0   # extrusion height (Z)

    # Cutout rectangle: larger side ~ 2/3 of base larger side
    cut_L = (2.0 / 3.0) * base_L
    cut_W = 18.0                 # choose a reasonable width for the "U" opening
    cut_depth = base_H           # cut all the way through (negative extrude)

    # Positioning: centered in X, attached to the top edge in Y
    # Base top edge in +Y is at y = base_W/2. To make the cutout touch that edge,
    # place the cutout center at y = base_W/2 - cut_W/2.
    cut_center_y = base_W / 2.0 - cut_W / 2.0

    # --- Model ---
    base = cq.Workplane("XY").rect(base_L, base_W).extrude(base_H)

    u_shape = (
        base
        .faces(">Z").workplane()
        .center(0, cut_center_y)
        .rect(cut_L, cut_W)
        .cutBlind(-cut_depth)  # negative extrude to cut down through the block
    )

    final_result = u_shape
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00682073/gpt_generated.stl")