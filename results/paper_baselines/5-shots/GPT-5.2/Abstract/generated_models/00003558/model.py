
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    length = 60.0  # X dimension (mm)
    width  = 40.0  # Y dimension (mm)
    height = 20.0  # Z dimension (mm)

    final_result = cq.Workplane("XY").box(length, width, height)
    return final_result

final_result = create_cad()
