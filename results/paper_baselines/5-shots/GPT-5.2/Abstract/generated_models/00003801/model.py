
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (mm)
    outer_d = 60.0
    inner_d = 30.0
    height = 20.0

    final_result = (
        cq.Workplane("XY")
        .circle(outer_d / 2.0)
        .circle(inner_d / 2.0)   # second circle creates the inner cutout (annulus)
        .extrude(height)
    )
    return final_result

final_result = create_cad()
