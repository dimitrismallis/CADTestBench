
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Two identical thin rectangular prisms (marginally extruded rectangles)
    # joined along a long edge, forming an L-shape like a floor meeting a wall.
    length = 120.0   # along X
    width  = 60.0    # along Y (for the "floor" plate)
    height = 4.0     # thickness of each plate (marginal extrusion)

    # Floor plate: lies in XY, extruded up in +Z
    floor = (
        cq.Workplane("XY")
        .box(length, width, height, centered=(True, True, False))
    )

    # Wall plate: same dimensions, rotated so its "width" becomes vertical (Z),
    # and positioned so it shares the long edge with the floor at y = +width/2.
    wall = (
        cq.Workplane("XY")
        .box(length, height, width, centered=(True, False, False))
        .translate((0, width / 2.0, 0))
    )

    final_result = floor.union(wall)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00002221/gpt_generated.stl")