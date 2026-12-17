
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    result = (
        cq.Workplane("XY")
        .circle(0.27226)
        .extrude(1.23718)
    )
    return result

final_result = create_cad()
