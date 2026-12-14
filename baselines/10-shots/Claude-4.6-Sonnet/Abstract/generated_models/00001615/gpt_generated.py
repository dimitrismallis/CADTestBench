
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Main cylinder dimensions
    radius = 20.0
    height = 60.0

    # Create the main cylinder
    cylinder = (
        cq.Workplane("XY")
        .cylinder(height, radius)
    )

    # Cut portion dimensions: 1/4 of diameter = 1/4 of (2*radius), 1/4 of height
    cut_radius = radius / 4        # 1/4 of the diameter means 1/4 of 2r = r/2 radius
    cut_height = height / 4        # 1/4 of the height

    # Position the cutting box at the top of the cylinder
    # Place it offset so it removes a quarter-ish section from the top edge
    cut_box = (
        cq.Workplane("XY")
        .transformed(offset=cq.Vector(radius / 2, radius / 2, height / 2 - cut_height / 2))
        .box(radius, radius, cut_height)
    )

    # Subtract the cut from the cylinder
    result = cylinder.cut(cut_box)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00001615/gpt_generated.stl")