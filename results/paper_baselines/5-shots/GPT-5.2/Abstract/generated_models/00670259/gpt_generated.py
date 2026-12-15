
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Long rectangular hollow pipe (tube)
    length = 200.0   # along X
    width = 40.0     # outer Y
    height = 25.0    # outer Z
    wall = 3.0       # wall thickness

    # Outer box minus inner box to form a rectangular pipe
    outer = cq.Workplane("XY").box(length, width, height, centered=True)
    inner = cq.Workplane("XY").box(
        length + 0.2,                 # slightly longer to ensure clean through-cut
        width - 2 * wall,
        height - 2 * wall,
        centered=True
    )

    final_result = outer.cut(inner)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00670259/gpt_generated.stl")