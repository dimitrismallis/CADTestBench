
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    width = 0.75
    diameter = 0.249945
    radius = diameter / 2.0
    z_offset = 0.125404

    # Base cylinder: axis along Y so "width" maps naturally to cylinder height
    cyl1 = cq.Workplane("XY").cylinder(height=width, radius=radius, direct=(0, 1, 0))

    # Second cylinder: same, translated along global Z
    cyl2 = cyl1.translate((0, 0, z_offset))

    # Subtract to form crescent
    crescent = cyl1.cut(cyl2)

    # Translate by half the width in -Y to center it as requested
    final_result = crescent.translate((0, -width / 2.0, 0))

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00673733/gpt_generated.stl")