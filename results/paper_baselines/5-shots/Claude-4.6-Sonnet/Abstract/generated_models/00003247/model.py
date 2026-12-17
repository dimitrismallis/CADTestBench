
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # A long rectangular prism with dimensions 200mm x 30mm x 30mm
    result = (
        cq.Workplane("XY")
        .box(200, 30, 30)
    )
    return result

final_result = create_cad()
