
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Crescent parameters (all in mm)
    outer_r = 30.0          # outer circle radius
    inner_r = 22.0          # inner "cut" circle radius
    offset_x = 10.0         # offset of inner circle center to create the crescent
    thickness = 8.0         # extrusion height

    # Create a 2D crescent by subtracting an offset circle from a larger circle, then extrude
    crescent_2d = (
        cq.Workplane("XY")
        .circle(outer_r)
        .cut(cq.Workplane("XY").center(offset_x, 0).circle(inner_r))
    )

    final_result = crescent_2d.extrude(thickness)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00673733/gpt_generated.stl")