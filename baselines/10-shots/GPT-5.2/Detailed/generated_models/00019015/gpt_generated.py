
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions
    cyl_h = 0.468766
    cyl_d = 1.31858
    cyl_r = cyl_d / 2.0

    prism_len = 1.5
    prism_w = 0.1875
    prism_h = 0.075

    # Cylinder centered on origin, standing on XY (Z up)
    cylinder = cq.Workplane("XY").cylinder(cyl_h, cyl_r)

    # Rectangular prism placed on top of cylinder, centered over it
    # Cylinder top face is at +cyl_h/2 (since centered=True by default for cylinder)
    # Prism center should be at (cyl_h/2 + prism_h/2)
    prism_z = (cyl_h / 2.0) + (prism_h / 2.0)
    prism = (
        cq.Workplane("XY")
        .workplane(offset=prism_z)
        .box(prism_len, prism_w, prism_h, centered=(True, True, True))
    )

    final_result = cylinder.union(prism)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00019015/gpt_generated.stl")