
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    bottom_width = 80.0   # longer base
    top_width = 40.0      # shorter base
    height = 30.0         # trapezoid height in Y
    thickness = 10.0      # extrusion in Z

    # Isosceles trapezoid centered on X, with bottom at y=0 and top at y=height
    pts = [
        (-bottom_width / 2, 0.0),
        ( bottom_width / 2, 0.0),
        ( top_width / 2,    height),
        (-top_width / 2,    height),
    ]

    final_result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(thickness)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00520570/gpt_generated.stl")