
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    base_length = 60.0   # X dimension of the base rectangle
    base_width  = 40.0   # Y dimension of the base rectangle
    height      = 20.0   # Z extrusion height

    # Cutout rectangle: larger side (length) is ~2/3 of base_length
    cut_length  = base_length * (2.0 / 3.0)   # ~40.0
    cut_width   = base_width                   # same depth as base (goes all the way through in Y)

    # --- Base block ---
    # Extrude the base rectangle along Z
    base = (
        cq.Workplane("XY")
        .rect(base_length, base_width)
        .extrude(height)
    )

    # --- Cutout ---
    # The cutout rectangle is centered in X (middle of the block),
    # connected to the top edge in Y (front face, +Y side).
    # We place the cutout workplane on the top face (>Z).
    # The cutout is centered at x=0, and its front edge aligns with
    # the front edge of the base (y = +base_width/2).
    # So the cutout center in Y = base_width/2 - cut_width/2
    cut_y_center = base_width / 2.0 - cut_width / 2.0

    result = (
        base
        .faces(">Z")
        .workplane()
        .center(0, cut_y_center)          # shift origin to cutout center on top face
        .rect(cut_length, cut_width)
        .cutBlind(-height)                # cut downward through the full height
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00682073/gpt_generated.stl")