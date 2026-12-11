
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    height = 0.75
    diameter = 0.419231
    radius = diameter / 2.0

    c1 = (-0.09259, -0.022198, height / 2.0)
    c2 = (0.082574, 0.01872, height / 2.0)

    # Sketch two overlapping circles on the XY plane, then extrude to height
    result = (
        cq.Workplane("XY")
        .moveTo(c1[0], c1[1]).circle(radius)
        .moveTo(c2[0], c2[1]).circle(radius)
        .extrude(height)
    )

    # Shift so the solids are centered at the requested Z = height/2 (i.e., bottom at Z=0)
    result = result.translate((0, 0, height / 2.0))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00671938/gpt_generated.stl")