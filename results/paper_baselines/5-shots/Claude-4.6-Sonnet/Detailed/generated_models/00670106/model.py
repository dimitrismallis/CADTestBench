
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    radius = 1.5 / 2
    height = 0.440903

    result = (
        cq.Workplane("YZ")
        .circle(radius)
        .extrude(height)
    )
    return result

final_result = create_cad()
