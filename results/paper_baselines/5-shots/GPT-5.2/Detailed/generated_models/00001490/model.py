
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    height = 0.48649
    radius = 0.75
    cut_diameter = 0.243243243243244

    final_result = (
        cq.Workplane("XY")
        .circle(radius)
        .extrude(height)
        .faces(">Z").workplane()
        .hole(cut_diameter)
    )
    return final_result

final_result = create_cad()
