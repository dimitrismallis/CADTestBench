
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    length = 1.5
    width = 0.83721
    height = 0.07849

    result = (
        cq.Workplane("XY")
        .box(length, width, height)
    )
    return result

final_result = create_cad()
