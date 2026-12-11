
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    length = 1.09115
    width  = 1.5
    height = 0.361568

    cyl_diameter = 0.427203
    cyl_radius   = cyl_diameter / 2.0
    cyl_height   = 0.271176

    # --- Create the rectangular block ---
    block = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
    )

    # --- On the top face, add a centered cylinder ---
    final_result = (
        block
        .faces(">Z")
        .workplane()
        .circle(cyl_radius)
        .extrude(cyl_height)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00681754/gpt_generated.stl")