
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define square dimensions
    square_size = 50.0      # 50mm x 50mm square
    extrude_depth = 3.0     # Slight extrusion of 3mm
    hole_diameter = 2.0     # Very small hole of 2mm diameter

    result = (
        cq.Workplane("XY")
        # Draw the square sketch
        .rect(square_size, square_size)
        # Slightly extrude it
        .extrude(extrude_depth)
        # Select the top face and create a small center hole
        .faces(">Z")
        .workplane()
        .hole(hole_diameter)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00672804/gpt_generated.stl")