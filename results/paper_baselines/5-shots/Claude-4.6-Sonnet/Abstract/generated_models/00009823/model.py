
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Create a hexagon shape extruded to give it some thickness
    result = (
        cq.Workplane("XY")
        .polygon(6, 30)  # 6 sides, 30mm circumradius
        .extrude(5)      # 5mm thickness
    )
    return result

final_result = create_cad()
