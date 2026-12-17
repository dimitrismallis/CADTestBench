
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions in meters
    length = 0.61135
    width  = 0.36026
    height = 0.33843

    # Centered at origin by default
    final_result = cq.Workplane("XY").box(length, width, height, centered=(True, True, True))
    return final_result

final_result = create_cad()
