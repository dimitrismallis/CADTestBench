
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    square_size = 50.0      # Side length of the square (mm)
    extrude_height = 3.0    # Slight extrusion height (mm)
    hole_diameter = 2.0     # Very small hole diameter (mm)

    # Create the square base and extrude it
    result = (
        cq.Workplane("XY")
        .rect(square_size, square_size)   # Draw a square sketch
        .extrude(extrude_height)          # Slightly extrude it
        .faces(">Z")                      # Select the top face
        .workplane()                      # Set workplane on top face
        .hole(hole_diameter)              # Create a small hole at the center
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00672804/gpt_generated.stl")