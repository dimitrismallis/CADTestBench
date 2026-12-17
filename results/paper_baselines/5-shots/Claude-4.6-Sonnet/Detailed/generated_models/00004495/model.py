
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    outer_radius = 0.85714 / 2
    inner_radius = 0.535714 / 2
    height = 0.75

    result = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .circle(inner_radius)
        .extrude(height)
    )
    return result

final_result = create_cad()
