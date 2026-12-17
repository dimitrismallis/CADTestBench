
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # A rectangular prism that is short (height), wide (width), and very long (length)
    length = 200.0  # very long
    width  = 40.0   # wide
    height = 10.0   # short

    final_result = cq.Workplane("XY").box(length, width, height)
    return final_result

final_result = create_cad()
