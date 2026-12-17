
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters
    r = 15.0          # radius of each circle (mm)
    offset = 18.0     # center-to-center offset between circles (mm)
    height = 25.0     # extrusion height (mm)

    # Create two overlapping circles on the XY plane and extrude the union
    final_result = (
        cq.Workplane("XY")
        .circle(r)
        .center(offset, 0)
        .circle(r)
        .extrude(height)
    )
    return final_result

final_result = create_cad()
