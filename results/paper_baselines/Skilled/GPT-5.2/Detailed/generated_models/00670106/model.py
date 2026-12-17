
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters
    diameter = 1.5
    radius = diameter / 2.0
    height = 0.440903

    # Create a cylinder whose axis is aligned with the X-axis
    final_result = (
        cq.Workplane("XY")
        .cylinder(height=height, radius=radius, direct=(1, 0, 0))
    )

    return final_result

final_result = create_cad()
