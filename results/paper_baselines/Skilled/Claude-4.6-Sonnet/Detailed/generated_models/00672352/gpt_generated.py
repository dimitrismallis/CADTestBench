
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    length = 0.75
    width = 0.375
    height = 0.015611

    hole_diameter = 0.09375
    hole_radius = hole_diameter / 2
    padding = 0.015625

    # Calculate hole center position
    # Rectangle is centered at origin, so corners are at ±length/2, ±width/2
    hole_x = (length / 2) - padding - hole_radius
    hole_y = (width / 2) - padding - hole_radius

    # --- Model ---
    result = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
        .faces(">Z")
        .workplane()
        .center(hole_x, hole_y)
        .hole(hole_diameter)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00672352/gpt_generated.stl")