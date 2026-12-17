
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Ring parameters (mm)
    outer_d = 40.0
    inner_d = 25.0
    length_y = 60.0  # extrusion distance along +Y

    # Create an annulus on the XZ plane (so its normal is +Y), then extrude along Y
    final_result = (
        cq.Workplane("XZ")
        .circle(outer_d / 2.0)
        .circle(inner_d / 2.0)
        .extrude(length_y)
    )
    return final_result

final_result = create_cad()
