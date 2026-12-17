
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    width = 60.0       # square width (mm)
    height = 60.0      # square height (mm)
    corner_radius = 8.0  # fillet radius for rounded corners (mm)
    extrude_depth = 15.0  # extrusion depth (mm)

    # Create a rounded square (rectangle with filleted corners) and extrude it
    final_result = (
        cq.Workplane("XY")
        .rect(width, height)          # draw a square profile
        .vertices()                   # select all 4 corner vertices
        .fillet(corner_radius)        # round each corner
        .extrude(extrude_depth)       # extrude the profile upward along +Z
    )

    return final_result

final_result = create_cad()
