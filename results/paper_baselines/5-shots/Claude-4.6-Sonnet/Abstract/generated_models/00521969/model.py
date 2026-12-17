
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    width = 60       # mm
    height = 60      # mm
    thickness = 15   # mm
    radius = 10      # corner fillet radius in mm

    result = (
        cq.Workplane("XY")
        .rect(width, height)
        .vertices()
        .fillet(radius)
        .extrude(thickness)
    )

    return result

final_result = create_cad()
