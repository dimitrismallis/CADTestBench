
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    length = 0.21429   # X dimension
    width  = 0.75      # Y dimension
    height = 0.21429   # Z dimension
    hole_diameter = 0.05371
    hole_radius = hole_diameter / 2
    padding = 0.048699  # distance from edge to hole center

    # --- Base rectangular solid ---
    base = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
    )

    # --- Drill two cylindrical holes through the solid ---
    # Holes are positioned along the Y axis (length of 0.75),
    # close to each end, with padding from the edges.
    # Hole centers at Y = ±(width/2 - padding)
    hole_y1 =  (width / 2 - padding)
    hole_y2 = -(width / 2 - padding)

    result = (
        base
        .faces(">Z")
        .workplane()
        .pushPoints([(0, hole_y1), (0, hole_y2)])
        .hole(hole_diameter)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00033624/gpt_generated.stl")