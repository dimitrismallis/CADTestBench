
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (mm)
    cyl_d = 80.0
    cyl_h = 12.0

    prism_len = cyl_d + 10.0   # slightly longer than cylinder diameter
    prism_w = 18.0             # narrow
    prism_h = 10.0             # short

    cylinder = cq.Workplane("XY").cylinder(cyl_h, cyl_d / 2.0)

    # Place prism horizontally on top of cylinder (along X), centered
    prism = (
        cq.Workplane("XY")
        .box(prism_len, prism_w, prism_h)
        .translate((0, 0, cyl_h / 2.0 + prism_h / 2.0))
    )

    final_result = cylinder.union(prism)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00019015/gpt_generated.stl")