
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    length = 0.3
    width = 0.7
    height = 0.3

    final_result = cq.Workplane("XY").box(length, width, height)
    return final_result

final_result = create_cad()
