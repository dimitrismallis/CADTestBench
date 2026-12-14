
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions for the rectangular block
    length = 1.09115
    width = 1.5
    height = 0.361568

    # Dimensions for the cylinder
    diameter = 0.427203
    radius = diameter / 2
    cyl_height = 0.271176

    # Create the rectangular block
    block = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
    )

    # On top of the block, add a cylinder centered on the rectangle
    result = (
        block
        .faces(">Z")
        .workplane()
        .circle(radius)
        .extrude(cyl_height)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00681754/gpt_generated.stl")