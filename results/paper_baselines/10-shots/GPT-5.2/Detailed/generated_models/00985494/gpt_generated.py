
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Trapezium (isosceles trapezoid) dimensions
    bottom_len = 0.495408
    top_len = 0.148743
    trap_height = 0.233091
    prism_width = 0.744939  # extrusion distance (+Z)

    # Centered trapezium in XY:
    # Place bottom base at y = -h/2 and top base at y = +h/2, symmetric about Y axis.
    yb = -trap_height / 2.0
    yt =  trap_height / 2.0
    xb = bottom_len / 2.0
    xt = top_len / 2.0

    pts = [
        (-xb, yb),  # bottom-left
        ( xb, yb),  # bottom-right
        ( xt, yt),  # top-right
        (-xt, yt),  # top-left
    ]

    final_result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(prism_width, both=False)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00985494/gpt_generated.stl")