
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    outer_radius = 20   # mm
    inner_radius = 12   # mm  (medium-sized inner radius)
    height       = 200  # mm  (very long)

    result = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .circle(inner_radius)
        .extrude(height)
    )
    return result

final_result = create_cad()
