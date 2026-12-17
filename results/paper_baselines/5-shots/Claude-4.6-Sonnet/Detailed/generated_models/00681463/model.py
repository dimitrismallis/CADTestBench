
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    length = 1.5
    width = 0.004152
    height = 0.720946
    fillet_radius = 0.077855

    # Create the rectangular box
    result = (
        cq.Workplane("XY")
        .box(length, width, height)
    )

    # Fillet the edges along the length (edges parallel to X-axis)
    # These are the edges on the top and bottom faces that run along the length
    result = (
        result
        .edges("|X")
        .fillet(fillet_radius)
    )

    return result

final_result = create_cad()
