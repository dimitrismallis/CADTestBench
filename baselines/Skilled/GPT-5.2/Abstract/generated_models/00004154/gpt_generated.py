
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    # Parameters (mm)
    length = 60.0      # X size
    width  = 30.0      # Y size
    corner_r = 6.0     # corner fillet radius
    height = 12.0      # extrusion height (+Z)

    # Build a rounded rectangle profile and extrude
    final_result = (
        cq.Workplane("XY")
        .rect(length, width)
        .vertices()
        .fillet(corner_r)
        .extrude(height)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00004154/gpt_generated.stl")