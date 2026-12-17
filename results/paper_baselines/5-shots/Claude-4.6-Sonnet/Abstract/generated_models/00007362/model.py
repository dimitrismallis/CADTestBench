
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # A rectangular prism that is short (height), wide, and very long
    # Length: 200mm (very long), Width: 60mm (wide), Height: 15mm (short)
    result = (
        cq.Workplane("XY")
        .box(200, 60, 15)
    )
    return result

final_result = create_cad()
