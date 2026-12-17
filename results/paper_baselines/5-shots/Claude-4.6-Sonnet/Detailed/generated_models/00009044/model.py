
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    outer_radius = 1.5 / 2
    cutout_radius = 0.237219 / 2
    height = 0.375

    result = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .extrude(height)
        .faces(">Z").workplane()
        .circle(cutout_radius)
        .cutThruAll()
    )
    return result

final_result = create_cad()
