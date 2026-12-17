
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    height = 0.09494
    outer_diameter = 1.5
    hole_diameter = 0.93038

    outer_radius = outer_diameter / 2
    hole_radius = hole_diameter / 2

    # Create the outer cylinder
    result = (
        cq.Workplane("XY")
        .cylinder(height, outer_radius)
        .faces(">Z")
        .workplane()
        .hole(hole_diameter)
    )

    return result

final_result = create_cad()
