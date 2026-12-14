
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    base_len = 120.0   # long base of the isosceles triangle
    height   = 25.0    # triangle height (apex above base midpoint)
    thickness = 10.0   # extrusion distance in +Z

    # Define an isosceles triangle centered on X=0:
    # Base endpoints: (-base_len/2, 0) and (base_len/2, 0)
    # Apex: (0, height)
    pts = [
        (-base_len / 2.0, 0.0),
        ( base_len / 2.0, 0.0),
        (0.0, height),
    ]

    final_result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(thickness)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00520453/gpt_generated.stl")