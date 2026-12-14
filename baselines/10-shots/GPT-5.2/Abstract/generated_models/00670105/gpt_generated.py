
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    width = 60.0          # overall width of the pentagon
    rect_height = 30.0    # height of the rectangular lower part
    roof_height = 20.0    # height of the triangular "roof" part
    prism_height = 40.0   # extrusion height

    # Define a "house" pentagon: rectangle bottom + centered apex on top
    # Points are in CCW order
    pts = [
        (-width / 2, 0.0),                          # bottom-left
        ( width / 2, 0.0),                          # bottom-right
        ( width / 2, rect_height),                  # top-right of rectangle
        ( 0.0, rect_height + roof_height),          # apex
        (-width / 2, rect_height),                  # top-left of rectangle
    ]

    result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(prism_height)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00670105/gpt_generated.stl")