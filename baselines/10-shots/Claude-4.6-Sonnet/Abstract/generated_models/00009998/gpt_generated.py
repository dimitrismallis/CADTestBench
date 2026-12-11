
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Rectangle dimensions: length ~5x width
    width = 20.0
    length = 100.0  # 5 * width
    thickness = 5.0

    # Cylinder dimensions: radius ~1/3 of width
    cyl_radius = width / 3.0  # ~6.67mm
    cyl_height = thickness + 10.0  # slightly taller than the base

    # Create the extruded rectangle centered at origin
    base = (
        cq.Workplane("XY")
        .box(length, width, thickness)
    )

    # Place cylinder on one side (near the end at x = +length/2)
    # Position it close to the edge: x = length/2 - cyl_radius (just touching the edge)
    cyl_x = length / 2.0 - cyl_radius
    cyl_y = 0.0
    cyl_z = thickness / 2.0  # sit on top of the base plate

    cylinder = (
        cq.Workplane("XY")
        .workplane(offset=cyl_z)
        .center(cyl_x, cyl_y)
        .circle(cyl_radius)
        .extrude(cyl_height)
    )

    result = base.union(cylinder)
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00009998/gpt_generated.stl")