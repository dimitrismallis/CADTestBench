
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Your CAD generation code goes here ---

    # Define parameters
    side_length = 10.0   # Length of each side of the square (mm)
    extrude_height = 5.0 # Height to extrude (mm)

    # Create a square on the XY plane and extrude it
    final_result = (
        cq.Workplane("XY")
        .rect(side_length, side_length)  # Draw a square (rectangle with equal sides)
        .extrude(extrude_height)         # Extrude upward along +Z
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00008597/gpt_generated.stl")