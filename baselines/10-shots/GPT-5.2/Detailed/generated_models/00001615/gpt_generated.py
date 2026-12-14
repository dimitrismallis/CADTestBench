
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (units as given)
    cyl_h = 1.5
    cyl_d = 0.6
    cyl_r = cyl_d / 2.0

    cut_len = 0.235          # along X
    cut_w = cyl_d            # along Y
    cut_h = 0.292            # along Z (downwards from top)

    # Base cylinder centered on origin (Z spans [-h/2, +h/2])
    solid = cq.Workplane("XY").circle(cyl_r).extrude(cyl_h)

    # Cut a rectangular prism starting at the top-center and extending downward:
    # - Place the box so its top face coincides with the cylinder's top face
    # - Place it so it starts at X=0 (center plane) and extends in +X by cut_len
    # - Center it in Y so it spans the full diameter
    # - Height extends downward by cut_h
    top_z = cyl_h / 2.0
    cut_box = (
        cq.Workplane("XY")
        .transformed(offset=(cut_len / 2.0, 0.0, top_z - cut_h / 2.0))
        .box(cut_len, cut_w, cut_h, centered=True)
    )

    final_result = solid.cut(cut_box)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00001615/gpt_generated.stl")