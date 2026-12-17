
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    result = (
        cq.Workplane("XY")
        .rect(0.02812, 0.02812)
        .extrude(0.75)
    )
    return result

final_result = create_cad()
