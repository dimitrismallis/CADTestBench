
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    side = 0.02812
    height = 0.75

    # --- Model: square profile on XY, extruded in +Z ---
    final_result = (
        cq.Workplane("XY")
        .rect(side, side)
        .extrude(height)
    )

    return final_result

final_result = create_cad()
