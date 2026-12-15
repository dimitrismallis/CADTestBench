
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    bottom_len = 0.495408
    top_len    = 0.148743
    trap_h     = 0.233091
    width_z    = 0.744939  # extrusion distance (+Z)

    # Centered, regular (isosceles) trapezoid in the XY plane:
    # bottom base at y = -trap_h/2, top base at y = +trap_h/2
    yb = -trap_h / 2.0
    yt =  trap_h / 2.0
    xb = bottom_len / 2.0
    xt = top_len / 2.0

    pts = [(-xb, yb), (xb, yb), (xt, yt), (-xt, yt)]

    prism = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(width_z, centered=(True, True, True))
    )

    final_result = prism
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00985494/gpt_generated.stl")