
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    bottom_width = 60.0   # longer base of trapezium (along X)
    top_width    = 30.0   # shorter base of trapezium (along X)
    height       = 20.0   # trapezium height (along Y)
    length       = 200.0  # prism length (extrude distance along +Z)

    # --- 2D sketch: isosceles trapezium on XY plane ---
    # Centered about X=0, with bottom at y=0 and top at y=height
    x1 = -bottom_width / 2.0
    x2 =  bottom_width / 2.0
    x3 =  top_width / 2.0
    x4 = -top_width / 2.0

    trapezium = (
        cq.Workplane("XY")
        .moveTo(x1, 0)
        .lineTo(x2, 0)
        .lineTo(x3, height)
        .lineTo(x4, height)
        .close()
    )

    # --- Extrude to make a long trapezoidal prism ---
    final_result = trapezium.extrude(length)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00998283/gpt_generated.stl")