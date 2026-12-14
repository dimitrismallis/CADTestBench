
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    prism_length = 1.0
    prism_width  = 0.1
    prism_height = 1.25

    hole_length  = 0.5
    hole_width   = 0.1   # matches prism width (through hole)
    hole_height  = 0.075

    bottom_padding = 0.25  # distance from base to bottom of hole

    # --- Main rectangular prism ---
    prism = (
        cq.Workplane("XY")
        .box(prism_length, prism_width, prism_height, centered=(True, True, False))
    )

    # --- Rectangular hole (slot) ---
    # The hole is centered horizontally (X), spans full width (Y),
    # and sits at bottom_padding from the base.
    # Center Z of hole = bottom_padding + hole_height / 2
    hole_center_z = bottom_padding + hole_height / 2.0

    hole = (
        cq.Workplane("XY")
        .box(hole_length, hole_width, hole_height, centered=(True, True, False))
        .translate((0, 0, hole_center_z))
    )

    # --- Subtract hole from prism ---
    result = prism.cut(hole)

    # --- Translate slightly for better positioning/visualization ---
    result = result.translate((0.5, 0.5, 0.1))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00521025/gpt_generated.stl")