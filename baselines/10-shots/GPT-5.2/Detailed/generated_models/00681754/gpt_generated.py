
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    length = 1.09115
    width = 1.5
    block_height = 0.361568

    cyl_diameter = 0.427203
    cyl_height = 0.271176

    # Base block: sketch rectangle on XY and extrude up
    block = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(block_height)
    )

    # Cylinder on top face: centered circle and extrude up
    final_result = (
        block
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .circle(cyl_diameter / 2.0)
        .extrude(cyl_height)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00681754/gpt_generated.stl")