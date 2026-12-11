
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---

    # Trapezoid parameters (mm)
    bottom_width = 60.0   # longer base
    top_width = 30.0      # shorter base
    height = 25.0         # trapezoid height in Y
    prism_length = 40.0   # extrusion distance in +Z

    # Define trapezoid vertices (centered about X=0, with bottom at y=0)
    x0 = -bottom_width / 2.0
    x1 =  bottom_width / 2.0
    x2 =  top_width / 2.0
    x3 = -top_width / 2.0

    trapezoid = (
        cq.Workplane("XY")
        .moveTo(x0, 0)
        .lineTo(x1, 0)
        .lineTo(x2, height)
        .lineTo(x3, height)
        .close()
    )

    final_result = trapezoid.extrude(prism_length)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00675952/gpt_generated.stl")