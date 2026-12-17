import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    cyl_radius = 20
    cyl_height = 30
    rect_width = 10
    rect_height = 15

    # Create the main cylinder
    cyl = cq.Workplane("XY").cylinder(cyl_height, cyl_radius)

    # Create the rectangular cutout (centered, passes completely through the cylinder)
    rect_cut = (
        cq.Workplane("XY")
        .center(0, 0)
        .rect(rect_width, rect_height)
        .extrude(cyl_height * 2, both=True)
    )

    # Subtract the rectangle from the cylinder
    result = cyl.cut(rect_cut)
    return result

final_result = create_cad()
