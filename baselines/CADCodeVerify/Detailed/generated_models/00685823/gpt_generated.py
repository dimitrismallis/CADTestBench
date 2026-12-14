import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    length = 0.668421
    width = 0.334211
    height = 0.668421
    circle_d = 0.2625

    # Create the main block
    block = cq.Workplane("XY").rect(length, width).extrude(height)

    # Position for the circular cutout (top-right corner)
    circle_center = (length/2, width/2)

    # Create a quarter cylinder for the cutout
    # Start with a full cylinder at the corner
    cut_cylinder = (
        cq.Workplane("XY")
        .center(*circle_center)
        .circle(circle_d/2)
        .extrude(height)
    )
    # Intersect with a square to keep only the quadrant inside the block
    quadrant_mask = (
        cq.Workplane("XY")
        .center(length/2 - circle_d/2, width/2 - circle_d/2)
        .rect(circle_d/2, circle_d/2)
        .extrude(height)
    )
    quadrant_cut = cut_cylinder.intersect(quadrant_mask)

    # Subtract the quadrant from the block
    result = block.cut(quadrant_cut)

    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00685823/gpt_generated.stl')