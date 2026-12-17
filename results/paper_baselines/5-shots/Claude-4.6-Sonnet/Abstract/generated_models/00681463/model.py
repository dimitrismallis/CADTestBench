
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    length = 100
    width = 60
    height = 10
    fillet_radius = 10

    result = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
        .edges("|Z")
        .fillet(fillet_radius)
    )
    return result

final_result = create_cad()
