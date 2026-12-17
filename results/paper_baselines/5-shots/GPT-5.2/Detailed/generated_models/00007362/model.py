
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    length = 0.75
    width = 0.06429
    height = 0.03929

    final_result = (
        cq.Workplane("XY")
        .box(length, width, height, centered=(True, True, True))
    )
    return final_result

final_result = create_cad()
