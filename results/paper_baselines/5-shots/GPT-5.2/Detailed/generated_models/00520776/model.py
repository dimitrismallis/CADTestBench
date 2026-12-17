
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    height = 0.381001
    outer_d = 1.5
    hole_d = 0.060198

    # Outer cylinder: draw circle on XY and positively extrude
    result = (
        cq.Workplane("XY")
        .circle(outer_d / 2.0)
        .extrude(height)
    )

    # Center hole: draw smaller circle on top face and negatively extrude through all
    result = (
        result
        .faces(">Z").workplane()
        .circle(hole_d / 2.0)
        .cutBlind(-height)
    )

    return result

final_result = create_cad()
