import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters for the "L" shape
    width = 40      # total width of the "L"
    height = 40     # total height of the "L"
    thickness = 10  # thickness of the "L" arms
    extrude_depth = 10  # extrusion depth

    # Create the vertical arm of the "L"
    vertical = (
        cq.Workplane("XY")
        .box(thickness, height, extrude_depth, centered=(False, False, False))
    )

    # Create the horizontal arm of the "L"
    horizontal = (
        cq.Workplane("XY")
        .box(width, thickness, extrude_depth, centered=(False, False, False))
    )

    # Combine the two arms to form the "L" shape
    l_shape = vertical.union(horizontal)

    return l_shape

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00520150/gpt_generated.stl')