
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Cylinder parameters
    cylinder_radius = 30  # mm
    cylinder_height = 40  # mm

    # Octagon parameters
    octagon_radius = 15  # mm (circumradius of the octagon)

    # Create the cylinder by sketching a circle and extruding it
    cylinder = (
        cq.Workplane("XY")
        .circle(cylinder_radius)
        .extrude(cylinder_height)
    )

    # Compute the 8 vertices of a regular octagon
    num_sides = 8
    octagon_points = [
        (
            octagon_radius * math.cos(2 * math.pi * i / num_sides),
            octagon_radius * math.sin(2 * math.pi * i / num_sides)
        )
        for i in range(num_sides)
    ]

    # Create the octagonal hole by sketching a regular octagon on the top face
    # and cutting through the full height of the cylinder
    result = (
        cylinder
        .faces(">Z")
        .workplane()
        .polygon(num_sides, 2 * octagon_radius)
        .cutBlind(-cylinder_height)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00997536/gpt_generated.stl")