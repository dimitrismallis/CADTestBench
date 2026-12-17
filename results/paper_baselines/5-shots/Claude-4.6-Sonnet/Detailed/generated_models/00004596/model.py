
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    outer_radius = 0.75 / 2
    inner_radius = 0.3125 / 2
    height = 1.5

    # Create hollow cylinder oriented horizontally (along X axis)
    result = (
        cq.Workplane("YZ")
        .circle(outer_radius)
        .circle(inner_radius)
        .extrude(height)
    )

    return result

final_result = create_cad()
