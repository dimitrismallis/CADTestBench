
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    bottom_width = 60.0   # longer base of trapezium
    top_width = 30.0      # shorter base of trapezium
    height = 25.0         # distance between the parallel sides
    prism_length = 40.0   # extrusion distance (+Z)

    # Regular (isosceles) trapezium centered on the origin in XY:
    # bottom base at y = -height/2, top base at y = +height/2
    bw = bottom_width
    tw = top_width
    h = height

    pts = [
        (-bw / 2, -h / 2),  # bottom-left
        ( bw / 2, -h / 2),  # bottom-right
        ( tw / 2,  h / 2),  # top-right
        (-tw / 2,  h / 2),  # top-left
    ]

    final_result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(prism_length)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00985494/gpt_generated.stl")