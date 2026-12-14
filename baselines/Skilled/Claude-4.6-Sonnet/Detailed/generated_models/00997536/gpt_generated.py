
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    cylinder_diameter = 0.988192
    cylinder_radius = cylinder_diameter / 2
    cylinder_height = 0.75

    octagon_diameter = 0.79436
    octagon_radius = octagon_diameter / 2  # circumradius of the octagon

    # Step 1: Create the cylinder by extruding a circle
    cylinder = (
        cq.Workplane("XY")
        .circle(cylinder_radius)
        .extrude(cylinder_height)
    )

    # Step 2: Create the octagonal hole
    # A regular octagon with 8 sides, using polygon() which takes number of sides and diameter
    result = (
        cylinder
        .faces(">Z")
        .workplane()
        .polygon(8, octagon_diameter)
        .cutThruAll()
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00997536/gpt_generated.stl")