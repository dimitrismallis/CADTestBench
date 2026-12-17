
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Rectangle dimensions
    width = 100
    height = 60
    thickness = 5

    # Hole parameters
    hole_diameter = 6
    margin = 10  # distance from edges to hole centers

    result = (
        cq.Workplane("XY")
        .box(width, height, thickness)
        .faces(">Z").workplane()
        .rect(width - 2 * margin, height - 2 * margin, forConstruction=True)
        .vertices()
        .hole(hole_diameter)
    )

    return result

final_result = create_cad()
