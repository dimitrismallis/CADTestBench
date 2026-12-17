
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    outer_radius = 1.5 / 2
    inner_radius = 1.45232 / 2
    height = 0.01463

    result = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .circle(inner_radius)
        .extrude(height)
    )
    return result

final_result = create_cad()
