
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Tall (Z), very long (Y), very narrow (X)
    # Dimensions: width=5mm (narrow), length=200mm (very long), height=80mm (tall)
    result = (
        cq.Workplane("XY")
        .box(5, 200, 80)
    )
    return result

final_result = create_cad()
