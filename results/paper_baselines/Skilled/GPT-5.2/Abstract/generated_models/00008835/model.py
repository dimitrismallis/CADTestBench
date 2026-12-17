
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    side = 20.0          # mm, square side length
    extrude_h = 120.0    # mm, "extensive" extrusion height

    final_result = (
        cq.Workplane("XY")
        .rect(side, side)
        .extrude(extrude_h)
    )
    return final_result

final_result = create_cad()
