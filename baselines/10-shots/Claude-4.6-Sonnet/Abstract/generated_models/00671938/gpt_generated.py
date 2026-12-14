
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define the two overlapping circles
    # Circle 1: centered at (-10, 0) with radius 20mm
    # Circle 2: centered at (10, 0) with radius 20mm
    # They overlap since distance between centers (20mm) < sum of radii (40mm)

    circle1_center = (-10, 0)
    circle2_center = (10, 0)
    radius = 20

    # Create the first circle shape
    c1 = (
        cq.Workplane("XY")
        .moveTo(*circle1_center)
        .circle(radius)
        .extrude(30)
    )

    # Create the second circle shape
    c2 = (
        cq.Workplane("XY")
        .moveTo(*circle2_center)
        .circle(radius)
        .extrude(30)
    )

    # Union the two extruded cylinders to form the overlapping shape
    result = c1.union(c2)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00671938/gpt_generated.stl")