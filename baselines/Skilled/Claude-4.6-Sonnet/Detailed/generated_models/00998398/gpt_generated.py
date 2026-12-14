
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    extrude_length  = 0.75
    mid_length      = 0.234841
    bottom_length   = 0.11742
    mid_height      = 0.280088   # not directly used in vertex coords but defines the mid row y=0
    top_height      = 0.204477
    bottom_height   = 0.279461
    mid_shift       = 0.004644
    bottom_shift    = 0.002349

    # --- Pentagon vertices (in order) ---
    # Top vertex
    top          = (0,                                  top_height)
    # Middle right vertex
    mid_right    = ( mid_length / 2 + mid_shift,        0)
    # Bottom right vertex
    bot_right    = ( bottom_length / 2 + bottom_shift, -bottom_height)
    # Bottom left vertex
    bot_left     = (-bottom_length / 2 + bottom_shift, -bottom_height)
    # Middle left vertex
    mid_left     = (-mid_length / 2 + mid_shift,        0)

    # --- Build the sketch as a closed wire using the Fluent API ---
    result = (
        cq.Workplane("XY")
        .moveTo(*top)
        .lineTo(*mid_right)
        .lineTo(*bot_right)
        .lineTo(*bot_left)
        .lineTo(*mid_left)
        .close()
        .extrude(extrude_length)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00998398/gpt_generated.stl")