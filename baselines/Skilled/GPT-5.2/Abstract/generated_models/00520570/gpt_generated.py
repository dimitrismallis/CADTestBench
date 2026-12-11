
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    top_width = 30.0      # shorter (top) base
    bottom_width = 60.0   # longer (bottom) base
    height = 25.0         # trapezoid height (Y direction)
    thickness = 5.0       # extrusion thickness (Z direction)

    # --- 2D isosceles trapezoid profile (centered on X, symmetric) ---
    # Place bottom base at y = -height/2 and top base at y = +height/2
    yb = -height / 2.0
    yt =  height / 2.0
    xb = bottom_width / 2.0
    xt = top_width / 2.0

    profile = (
        cq.Workplane("XY")
        .moveTo(-xb, yb)
        .lineTo( xb, yb)
        .lineTo( xt, yt)
        .lineTo(-xt, yt)
        .close()
    )

    final_result = profile.extrude(thickness)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00520570/gpt_generated.stl")