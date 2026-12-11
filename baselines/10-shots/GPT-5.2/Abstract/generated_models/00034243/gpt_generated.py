
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (mm)
    outer_diam = 60.0
    height = 10.0

    hole_diam = 4.0
    hole_square_spacing = 30.0  # center-to-center spacing in X and Y (forms a square)

    # Base cylinder
    result = (
        cq.Workplane("XY")
        .circle(outer_diam / 2.0)
        .extrude(height)
    )

    # Four holes on a square pattern (through all)
    result = (
        result
        .faces(">Z").workplane()
        .rect(hole_square_spacing, hole_square_spacing, forConstruction=True)
        .vertices()
        .hole(hole_diam)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00034243/gpt_generated.stl")