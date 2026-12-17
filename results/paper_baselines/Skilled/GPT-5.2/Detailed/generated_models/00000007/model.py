
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    radius = 0.75
    height = 0.20923

    final_result = (
        cq.Workplane("XY")
        .circle(radius)
        .extrude(height)
    )

    return final_result

final_result = create_cad()
