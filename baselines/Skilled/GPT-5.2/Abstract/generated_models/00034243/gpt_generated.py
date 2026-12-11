
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    # Parameters
    outer_d = 40.0      # main cylinder diameter
    height  = 10.0      # extrusion height

    hole_d = 3.0        # small hole diameter
    hole_square = 20.0  # center-to-center spacing of holes in X and Y (square pattern)

    # Base cylinder
    part = (
        cq.Workplane("XY")
        .circle(outer_d / 2.0)
        .extrude(height)
    )

    # Four holes on the top face, positioned at the corners of a square
    part = (
        part
        .faces(">Z").workplane()
        .rect(hole_square, hole_square, forConstruction=True)
        .vertices()
        .hole(hole_d)
    )

    final_result = part
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00034243/gpt_generated.stl")