
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Long (X), narrow (Y), tall (Z)
    length = 200.0  # mm
    width  = 20.0   # mm
    height = 80.0   # mm

    final_result = cq.Workplane("XY").box(length, width, height)
    return final_result

final_result = create_cad()
