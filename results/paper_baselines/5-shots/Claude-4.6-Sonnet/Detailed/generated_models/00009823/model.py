
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    side_length = 1.5
    height = 0.016238

    result = (
        cq.Workplane("XY")
        .polygon(6, side_length * 2, circumscribed=False)
        .extrude(height)
    )
    return result

final_result = create_cad()
