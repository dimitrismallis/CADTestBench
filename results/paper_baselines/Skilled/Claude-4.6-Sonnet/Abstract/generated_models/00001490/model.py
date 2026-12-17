
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    outer_diameter = 100.0   # Large diameter (wider than tall)
    height = 40.0            # Height (less than diameter)
    hole_diameter = 10.0     # Small central cutout diameter

    # Create the large cylinder
    result = (
        cq.Workplane("XY")
        .cylinder(height, outer_diameter / 2)
        .faces(">Z")
        .workplane()
        .hole(hole_diameter)
    )

    return result

final_result = create_cad()
