
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    # Long (X), narrow (Y), tall (Z)
    length = 120.0  # X
    width  = 20.0   # Y
    height = 80.0   # Z

    final_result = cq.Workplane("XY").box(length, width, height, centered=True)
    return final_result

final_result = create_cad()
