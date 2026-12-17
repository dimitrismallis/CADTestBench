
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    height = 1.23718
    radius = 0.27226

    final_result = (
        cq.Workplane("XY")
        .circle(radius)
        .extrude(height)
    )
    return final_result

final_result = create_cad()
