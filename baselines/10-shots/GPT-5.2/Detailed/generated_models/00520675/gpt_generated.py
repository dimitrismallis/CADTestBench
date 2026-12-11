
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    height = 0.6
    diameter = 1.5
    radius = diameter / 2.0
    shell_thickness = 0.075

    # Create cylinder (CadQuery cylinder is centered by default, so base is at z = -height/2)
    result = cq.Workplane("XY").cylinder(height, radius)

    # Shell inward by selecting the top face as the opening face
    result = result.faces(">Z").shell(-shell_thickness)

    # Translate so the base center is at the origin (z from -height/2 to 0)
    result = result.translate((0, 0, height / 2.0))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00520675/gpt_generated.stl")