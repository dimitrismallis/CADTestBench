
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    length = 200.0   # long dimension (X)
    width  = 40.0    # short dimension (Y)
    height = 5.0     # slight extrusion (Z)

    # Cutout dimensions (~1/4 the length of the original)
    cutout_length = length / 4   # 50.0
    cutout_width  = width / 2    # 20.0 (half the width)
    cutout_depth  = height       # cut all the way through

    # --- Base rectangular solid ---
    base = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
    )

    # --- Cutout positioned towards the bottom-right ---
    # The base is centered at origin, so:
    #   right edge is at x = +length/2 = +100
    #   bottom edge is at y = -width/2 = -20
    #
    # Place the cutout so its right edge aligns with the right edge of the base
    # and its bottom edge aligns with the bottom edge of the base.
    # Center of cutout in X: right_edge - cutout_length/2 = 100 - 25 = 75
    # Center of cutout in Y: bottom_edge + cutout_width/2 = -20 + 10 = -10

    cutout_cx = (length / 2) - (cutout_length / 2)   #  75.0
    cutout_cy = -(width / 2) + (cutout_width / 2)    # -10.0

    final_result = (
        base
        .faces(">Z")
        .workplane()
        .center(cutout_cx, cutout_cy)
        .rect(cutout_length, cutout_width)
        .cutBlind(-height)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00997068/gpt_generated.stl")