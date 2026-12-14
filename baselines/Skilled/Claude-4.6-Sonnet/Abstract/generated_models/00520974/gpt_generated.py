
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    side_length = 10.0
    extrusion_length = 2 * side_length  # Twice the side length = 20.0

    # --- Model ---
    # Create a square on the XY plane and extrude it
    final_result = (
        cq.Workplane("XY")
        .rect(side_length, side_length)   # Draw a square (equal width and height)
        .extrude(extrusion_length)         # Extrude by twice the side length
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00520974/gpt_generated.stl")