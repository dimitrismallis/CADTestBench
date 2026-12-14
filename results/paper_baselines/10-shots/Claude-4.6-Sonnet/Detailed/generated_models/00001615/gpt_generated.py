
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Cylinder dimensions
    height = 1.5
    diameter = 0.6
    radius = diameter / 2

    # Cut dimensions
    cut_length = 0.235   # ~1/4 of diameter
    cut_width = 0.6      # equal to diameter
    cut_height = 0.292   # ~1/5 of height

    # Create the base cylinder
    cylinder = (
        cq.Workplane("XY")
        .cylinder(height, radius)
    )

    # Create the rectangular cut box
    # The cut should start from the top center and extend downward
    # Center the cut in X and Y, position it at the top of the cylinder
    # Cylinder is centered at origin, so top face is at Z = height/2
    # The cut box center Z = height/2 - cut_height/2
    cut_z = height / 2 - cut_height / 2

    cut_box = (
        cq.Workplane("XY")
        .workplane(offset=cut_z)
        .box(cut_length, cut_width, cut_height)
    )

    # Subtract the cut from the cylinder
    result = cylinder.cut(cut_box)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00001615/gpt_generated.stl")