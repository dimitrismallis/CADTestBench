
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    length_x = 0.1875
    width_y  = 0.1875
    height_z = 0.75
    pad = 0.014063  # wall thickness on each side

    inner_x = length_x - 2 * pad
    inner_y = width_y  - 2 * pad
    if inner_x <= 0 or inner_y <= 0:
        raise ValueError("Padding is too large; inner dimensions would be non-positive.")

    # Create outer solid and subtract inner void to form a rectangular pipe
    outer = cq.Workplane("XY").rect(length_x, width_y).extrude(height_z)
    inner = cq.Workplane("XY").rect(inner_x, inner_y).extrude(height_z)
    pipe = outer.cut(inner)

    # Rotate 90 degrees around the X axis (about global origin)
    pipe = pipe.rotate((0, 0, 0), (1, 0, 0), 90)

    return pipe

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00670256/gpt_generated.stl")