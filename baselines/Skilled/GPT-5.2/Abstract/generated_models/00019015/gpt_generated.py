
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    cyl_d = 60.0
    cyl_h = 12.0

    bar_len = 70.0   # slightly longer than cylinder diameter
    bar_w   = 12.0
    bar_h   = 8.0

    cylinder = cq.Workplane("XY").cylinder(cyl_h, cyl_d / 2.0)

    # Place the rectangular prism horizontally on top of the cylinder
    bar = (
        cq.Workplane("XY", origin=(0, 0, cyl_h / 2.0))
        .workplane(offset=bar_h / 2.0)
        .box(bar_len, bar_w, bar_h)
    )

    final_result = cylinder.union(bar)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00019015/gpt_generated.stl")