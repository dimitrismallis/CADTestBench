import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters
    side_length = 1.5
    n_sides = 6
    height = 0.05  # Reduced height to be much smaller than side length

    # For a regular hexagon, diameter across flats = 2 * side * cos(pi/n)
    diameter = 2 * side_length * math.cos(math.pi / n_sides)

    # Create hexagonal prism
    result = (
        cq.Workplane("XY")
        .polygon(n_sides, diameter)
        .extrude(height)
    )
    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00009823/gpt_generated.stl')