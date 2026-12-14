
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    length = 1.5
    width = 1.02857
    height = 0.17143
    hole_diameter = 0.095635
    inset_length = 0.263507   # inset from edges along length direction
    inset_width = 0.219429    # inset from edges along width direction

    # --- Rectangular Prism ---
    base = cq.Workplane("XY").box(length, width, height)

    # --- Four Corner Hole Positions ---
    # The box is centered at origin, so corners are at ±length/2, ±width/2
    # Inset from each edge to get hole centers
    x_offset = length / 2 - inset_length
    y_offset = width / 2 - inset_width

    hole_positions = [
        ( x_offset,  y_offset),
        (-x_offset,  y_offset),
        ( x_offset, -y_offset),
        (-x_offset, -y_offset),
    ]

    # --- Drill Holes on Top Face ---
    result = (
        base
        .faces(">Z")
        .workplane()
        .pushPoints(hole_positions)
        .hole(hole_diameter)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00006578/gpt_generated.stl")