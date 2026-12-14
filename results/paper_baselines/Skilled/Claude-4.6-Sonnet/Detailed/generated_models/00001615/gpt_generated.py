
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    height = 1.5
    diameter = 0.6
    radius = diameter / 2

    # Cut dimensions
    cut_length = 0.235   # ~1/4 of diameter, along X
    cut_width = 0.6      # equal to diameter, along Y
    cut_height = 0.292   # ~1/5 of height, along Z

    # Create the base cylinder
    cylinder = cq.Workplane("XY").cylinder(height, radius)

    # The cut starts from the top center and extends downward.
    # The rectangular cut is centered in Y (width = diameter),
    # centered in X at x=0 but offset so it covers from x=0 to x=cut_length
    # (i.e., one side of the top center).
    # "starts from the top center" means the cut box is positioned so its
    # top face aligns with the top of the cylinder (z = height/2),
    # and it extends downward by cut_height.

    # Cut box center:
    #   X: offset by cut_length/2 so the box starts at x=0 and goes to x=cut_length
    #   Y: centered at 0 (full width)
    #   Z: top of cylinder is at height/2, cut goes down cut_height,
    #      so center of cut box in Z = height/2 - cut_height/2

    cut_x_center = cut_length / 2
    cut_y_center = 0.0
    cut_z_center = height / 2 - cut_height / 2

    # Create the cutting box
    cut_box = (
        cq.Workplane("XY")
        .box(cut_length, cut_width, cut_height, centered=True)
        .translate((cut_x_center, cut_y_center, cut_z_center))
    )

    # Subtract the cut box from the cylinder
    result = cylinder.cut(cut_box)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00001615/gpt_generated.stl")