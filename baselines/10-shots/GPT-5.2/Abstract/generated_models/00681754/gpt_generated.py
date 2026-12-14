
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    rect_len = 80.0   # X direction
    rect_wid = 40.0   # Y direction
    rect_h   = 20.0   # block height (Z)

    cyl_d = rect_len / 4.0   # diameter is ~1/4 of rectangle length
    cyl_h = 30.0             # cylinder height

    # --- Base rectangular block ---
    base = (
        cq.Workplane("XY")
        .rect(rect_len, rect_wid)
        .extrude(rect_h)
    )

    # --- Cylinder on top, centered on the rectangle ---
    result = (
        base
        .faces(">Z").workplane()
        .circle(cyl_d / 2.0)
        .extrude(cyl_h)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00681754/gpt_generated.stl")