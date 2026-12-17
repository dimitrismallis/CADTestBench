
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    length = 0.66788
    width  = 0.75
    height = 0.32847

    # Create an extruded rectangle centered at the origin in the XY plane
    final_result = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
    )

    return final_result

final_result = create_cad()
