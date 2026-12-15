
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Cylinder dimensions
    cyl_diameter = 0.988192
    cyl_radius = cyl_diameter / 2
    height = 0.75

    # Octagonal hole dimensions
    oct_diameter = 0.79436
    oct_radius = oct_diameter / 2  # circumradius of the octagon

    # Create the cylinder
    cylinder = (
        cq.Workplane("XY")
        .circle(cyl_radius)
        .extrude(height)
    )

    # Create the regular octagon vertices for the hole
    # A regular octagon with circumradius oct_radius
    num_sides = 8
    angle_offset = math.pi / num_sides  # rotate so flat sides are horizontal

    octagon_points = [
        (
            oct_radius * math.cos(2 * math.pi * i / num_sides + angle_offset),
            oct_radius * math.sin(2 * math.pi * i / num_sides + angle_offset)
        )
        for i in range(num_sides)
    ]

    # Cut the octagonal hole through the cylinder
    result = (
        cylinder
        .faces(">Z")
        .workplane()
        .polygon(num_sides, oct_diameter)
        .cutThruAll()
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00997536/gpt_generated.stl")