
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    w = 60.0          # overall width
    rect_h = 30.0     # height of the lower rectangular portion
    roof_h = 20.0     # height of the upper "roof" portion
    prism_h = 40.0    # extrusion height

    # 2D profile: a "house" pentagon (rectangle bottom + triangular top)
    # Points are defined CCW starting at bottom-left.
    pts = [
        (-w/2, 0.0),                 # bottom-left
        ( w/2, 0.0),                 # bottom-right
        ( w/2, rect_h),              # top-right of rectangle
        ( 0.0, rect_h + roof_h),     # roof peak
        (-w/2, rect_h),              # top-left of rectangle
    ]

    pent_prism = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(prism_h)
    )

    final_result = pent_prism
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00670105/gpt_generated.stl")