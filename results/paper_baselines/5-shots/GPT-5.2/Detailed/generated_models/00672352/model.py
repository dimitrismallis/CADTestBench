
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    length = 0.75
    width = 0.375
    height = 0.015611

    hole_dia = 0.09375
    pad = 0.015625

    # Build base plate (centered about origin)
    plate = cq.Workplane("XY").box(length, width, height)

    # Compute hole center relative to plate center:
    # top-right corner is at (+length/2, +width/2)
    hole_x = (length / 2.0) - pad
    hole_y = (width / 2.0) - pad

    # Cut hole from top face
    result = (
        plate
        .faces(">Z").workplane()
        .center(hole_x, hole_y)
        .hole(hole_dia)
    )

    return result

final_result = create_cad()
