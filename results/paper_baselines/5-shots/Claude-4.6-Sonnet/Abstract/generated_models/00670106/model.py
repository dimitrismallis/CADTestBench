
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # A short cylinder with a very large diameter
    # Large diameter: 200mm, Short height: 20mm
    result = (
        cq.Workplane("XY")
        .circle(100)   # radius = 100mm → diameter = 200mm
        .extrude(20)   # short height of 20mm
    )
    return result

final_result = create_cad()
