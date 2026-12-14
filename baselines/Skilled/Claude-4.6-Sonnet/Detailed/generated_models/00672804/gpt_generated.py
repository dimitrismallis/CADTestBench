
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    side_length = 1.5       # Square side length (width and height)
    extrude_height = 0.1125 # Extrusion height
    hole_diameter = 0.15    # Hole diameter at center

    # Create the square base and extrude it
    result = (
        cq.Workplane("XY")
        .rect(side_length, side_length)
        .extrude(extrude_height)
    )

    # Create a hole in the center of the top face
    result = (
        result
        .faces(">Z")
        .workplane()
        .hole(hole_diameter)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00672804/gpt_generated.stl")