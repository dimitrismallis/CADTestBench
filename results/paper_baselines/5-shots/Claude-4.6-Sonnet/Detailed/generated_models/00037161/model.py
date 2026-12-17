
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Outer square dimensions
    outer_length = 1.5
    outer_width = 1.5
    height = 0.0255

    # Inner rectangle dimensions (cutout)
    inner_length = 0.12
    inner_width = 0.24

    # Create the outer square plate with a rectangular cutout in the center
    result = (
        cq.Workplane("XY")
        .box(outer_length, outer_width, height)
        .faces(">Z").workplane()
        .rect(inner_length, inner_width)
        .cutThruAll()
    )

    return result

final_result = create_cad()
