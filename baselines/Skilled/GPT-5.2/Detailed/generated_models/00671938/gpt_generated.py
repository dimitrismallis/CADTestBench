
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    height = 0.75
    diameter = 0.419231
    radius = diameter / 2.0

    # Cylinder center positions (given at z = height/2)
    c1 = (-0.09259, -0.022198)
    c2 = (0.082574, 0.01872)

    # --- Build: sketch two overlapping circles, then extrude ---
    final_result = (
        cq.Workplane("XY")
        .pushPoints([c1, c2])
        .circle(radius)
        .extrude(height, combine=True)
        .translate((0, 0, height / 2.0))
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00671938/gpt_generated.stl")