
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Cylinder: large diameter, short height
    cylinder_diameter = 80  # mm
    cylinder_height = 20    # mm

    # Rectangular prism: narrow, short height, length slightly longer than cylinder diameter
    rect_length = cylinder_diameter + 20  # slightly longer than cylinder diameter (100mm)
    rect_width = 15                        # narrow
    rect_height = 10                       # short

    # Create the cylinder centered at origin
    cylinder = (
        cq.Workplane("XY")
        .cylinder(cylinder_height, cylinder_diameter / 2)
    )

    # Create the rectangular prism sitting on top of the cylinder
    # Cylinder top face is at Z = cylinder_height / 2
    rect_z_bottom = cylinder_height / 2
    rect_prism = (
        cq.Workplane("XY")
        .workplane(offset=rect_z_bottom)
        .box(rect_length, rect_width, rect_height, centered=(True, True, False))
    )

    # Combine the two shapes
    result = cylinder.union(rect_prism)
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00019015/gpt_generated.stl")