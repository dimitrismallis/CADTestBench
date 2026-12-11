import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters
    n_sides = 8
    side_length = 1.00328
    height = 0.271665

    # Calculate the diameter (distance between two opposite vertices) for a regular octagon
    # diameter = side_length / sin(pi / n)
    diameter = side_length / math.sin(math.pi / n_sides)

    # Create the octagon and extrude
    result = (
        cq.Workplane("XY")
        .polygon(n_sides, diameter)
        .extrude(height)
        # Rotate 90 deg around X to make the octagonal face vertical
        .rotate((0,0,0), (1,0,0), 90)
        # Rotate 22.4 deg around Z
        .rotate((0,0,0), (0,0,1), 22.4)
        # Translate to the specified position
        .translate((-0.176576, 0, 0.286546))
    )
    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00670441/gpt_generated.stl')