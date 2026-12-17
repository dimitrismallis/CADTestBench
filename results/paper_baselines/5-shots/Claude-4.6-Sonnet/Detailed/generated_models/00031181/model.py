
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions in meters converted to mm (CadQuery default unit is mm)
    length = 0.61135 * 1000  # 611.35 mm
    width  = 0.36026 * 1000  # 360.26 mm
    height = 0.33843 * 1000  # 338.43 mm

    result = (
        cq.Workplane("XY")
        .box(length, width, height, centered=True)
    )
    return result

final_result = create_cad()
