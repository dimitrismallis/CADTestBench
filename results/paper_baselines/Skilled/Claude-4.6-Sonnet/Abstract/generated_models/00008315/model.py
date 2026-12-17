
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Tall, very long, and very narrow rectangular prism
    # length (Y) >> height (Z) >> width (X)
    length = 200.0   # very long
    width  = 5.0     # very narrow
    height = 40.0    # tall

    final_result = cq.Workplane("XY").box(width, length, height)
    return final_result

final_result = create_cad()
