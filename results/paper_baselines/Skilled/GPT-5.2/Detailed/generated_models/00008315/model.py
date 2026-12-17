
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided in the prompt)
    length = 0.75
    width  = 0.0075
    height = 0.075

    # box() is centered at the workplane origin by default (centered=True)
    final_result = cq.Workplane("XY").box(length, width, height, centered=True)

    return final_result

final_result = create_cad()
