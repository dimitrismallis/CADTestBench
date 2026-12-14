import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    length = 1.23418
    width = 0.617188
    height = 0.75

    cyl_height = 0.140625
    cyl_diameter = 0.380469
    cyl_radius = cyl_diameter / 2

    # Padding from each end along the length
    padding = 0.118359

    # Calculate X positions for the two cylinders (centered along width)
    cyl1_x = - (length / 2) + padding + cyl_radius
    cyl2_x = (length / 2) - padding - cyl_radius
    cyl_y = 0  # centered along width
    cyl_z = - (height / 2) - (cyl_height / 2)  # bottom of prism, cylinders attached

    # Create the main block
    block = cq.Workplane("XY").box(length, width, height)

    # Create the two cylinders and combine
    cylinders = (
        cq.Workplane("XY")
        .pushPoints([(cyl1_x, cyl_y), (cyl2_x, cyl_y)])
        .circle(cyl_radius)
        .extrude(cyl_height)
        .translate((0, 0, cyl_z))
    )

    # Union the cylinders to the block
    result = block.union(cylinders)

    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00520321/gpt_generated.stl')