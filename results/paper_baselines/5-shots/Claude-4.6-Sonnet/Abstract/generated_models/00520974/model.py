
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    side_length = 20.0
    extrusion_length = 2 * side_length  # Twice the side length = 40mm

    result = (
        cq.Workplane("XY")
        .rect(side_length, side_length)
        .extrude(extrusion_length)
    )
    return result

final_result = create_cad()
