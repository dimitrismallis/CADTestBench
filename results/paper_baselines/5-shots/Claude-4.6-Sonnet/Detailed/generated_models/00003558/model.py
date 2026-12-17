
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    result = (
        cq.Workplane("XY")
        .box(0.59437, 0.44577, 0.37148)
    )
    return result

final_result = create_cad()
