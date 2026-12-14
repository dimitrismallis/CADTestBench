
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    cyl_d = 40.0
    cyl_h = 60.0

    # Cutout is ~1/4 of the cylinder's diameter in X and Y,
    # and ~1/4 of the cylinder's height in Z, removed from the top.
    cut_xy = cyl_d * 0.25
    cut_z = cyl_h * 0.25

    # --- Base cylinder ---
    base = cq.Workplane("XY").circle(cyl_d / 2.0).extrude(cyl_h)

    # --- Cut a "corner" portion out of the top ---
    # Place a rectangular prism so it intersects the cylinder near the +X,+Y quadrant,
    # and only in the top quarter of the height.
    cut_tool = (
        cq.Workplane("XY")
        .workplane(offset=cyl_h - cut_z)  # start at the top-quarter region
        .center(cyl_d / 2.0 - cut_xy / 2.0, cyl_d / 2.0 - cut_xy / 2.0)
        .rect(cut_xy, cut_xy)
        .extrude(cut_z)
    )

    final_result = base.cut(cut_tool)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00001615/gpt_generated.stl")