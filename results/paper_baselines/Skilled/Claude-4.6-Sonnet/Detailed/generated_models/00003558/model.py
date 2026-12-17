
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Create a rectangular prism with specified dimensions
    length = 0.59437
    width  = 0.44577
    height = 0.37148

    final_result = cq.Workplane("XY").box(length, width, height)
    return final_result

final_result = create_cad()
