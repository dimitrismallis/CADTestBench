
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Number of sides for a regular octagon
    num_sides = 8
    # Circumradius (distance from center to vertex)
    radius = 20  # mm
    extrude_height = 10  # mm

    # Calculate the vertices of a regular octagon
    points = [
        (radius * math.cos(2 * math.pi * i / num_sides),
         radius * math.sin(2 * math.pi * i / num_sides))
        for i in range(num_sides)
    ]

    # Build the octagon polygon and extrude it
    result = (
        cq.Workplane("XY")
        .polygon(num_sides, radius * 2)  # polygon() takes diameter (2 * circumradius)
        .extrude(extrude_height)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00670441/gpt_generated.stl")