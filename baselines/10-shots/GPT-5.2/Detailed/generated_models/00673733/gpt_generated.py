
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (units as provided)
    width = 0.75
    diameter = 0.249945
    radius = diameter / 2.0
    z_offset = 0.125404

    # Base cylinder (axis along Z by default in CadQuery)
    cyl1 = cq.Workplane("XY").circle(radius).extrude(width)

    # Second cylinder, same dimensions, translated along Z
    cyl2 = cq.Workplane("XY").circle(radius).extrude(width).translate((0, 0, z_offset))

    # Subtract to form crescent-like volume
    crescent = cyl1.cut(cyl2)

    # Translate by half the width in negative Y to center it
    final_result = crescent.translate((0, -width / 2.0, 0))

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00673733/gpt_generated.stl")