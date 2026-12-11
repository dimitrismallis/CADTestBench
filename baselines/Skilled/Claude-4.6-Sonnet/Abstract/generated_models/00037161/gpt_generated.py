
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    square_size = 50.0       # Size of the outer square
    square_thickness = 2.0   # Thickness (height) of the square plate

    rect_width = 10.0        # Width of the tiny rectangle cutout
    rect_height = 5.0        # Height of the tiny rectangle cutout

    # Create the square plate
    square = cq.Workplane("XY").box(square_size, square_size, square_thickness)

    # Cut a tiny empty rectangle in the center of the square (through all)
    final_result = (
        square
        .faces(">Z")
        .workplane()
        .rect(rect_width, rect_height)
        .cutThruAll()
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00037161/gpt_generated.stl")