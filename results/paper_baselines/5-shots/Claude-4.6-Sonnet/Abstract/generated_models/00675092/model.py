
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define the vertices of a right triangle
    # Right angle at the origin, base along X-axis, height along Y-axis
    base   = 60.0   # mm
    height = 40.0   # mm
    depth  =  5.0   # mm (marginal extrusion)

    result = (
        cq.Workplane("XY")
        .moveTo(0, 0)                  # right-angle corner
        .lineTo(base, 0)               # base along X
        .lineTo(0, height)             # hypotenuse
        .close()                       # back to origin (vertical leg)
        .extrude(depth)
    )
    return result

final_result = create_cad()
