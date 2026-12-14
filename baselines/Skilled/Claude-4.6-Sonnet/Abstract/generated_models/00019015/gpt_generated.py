
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Cylinder: large diameter, short height
    cylinder_height = 20
    cylinder_radius = 60

    # Rectangular prism: narrow, short, length slightly longer than cylinder diameter
    rect_length = cylinder_radius * 2 + 20  # slightly longer than cylinder diameter
    rect_width = 15
    rect_height = 10

    # Create the cylinder
    cylinder = cq.Workplane("XY").cylinder(cylinder_height, cylinder_radius)

    # Place the rectangular prism on top of the cylinder
    # The cylinder top face is at z = cylinder_height / 2
    rect_z = cylinder_height / 2 + rect_height / 2

    rect_prism = (
        cq.Workplane("XY")
        .workplane(offset=rect_z)
        .box(rect_length, rect_width, rect_height)
    )

    # Combine both shapes
    final_result = cylinder.union(rect_prism)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00019015/gpt_generated.stl")