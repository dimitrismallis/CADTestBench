import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters
    width = 20
    length = width * 5
    thickness = 8
    cyl_radius = width / 3  # Cylinder radius is 1/3 of the width
    cyl_height = thickness

    # Create the base rectangle
    base = cq.Workplane("XY").box(length, width, thickness, centered=(True, True, False))

    # Position for the cylinder: attached to the right edge, centered in Y
    cyl_x = (length / 2) - (cyl_radius * 0.99)  # Attach to the left edge, very close
    cyl_y = 0
    cyl_z = 0  # Base aligned

    # Create the cylinder and union it to the base
    cylinder = (
        cq.Workplane("XY")
        .center(-length/2 + cyl_radius * 0.99, cyl_y)
        .circle(cyl_radius)
        .extrude(cyl_height)
    )

    result = base.union(cylinder)
    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00009998/gpt_generated.stl')