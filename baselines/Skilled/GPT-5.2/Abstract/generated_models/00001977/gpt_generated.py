
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    side = 40.0      # mm
    height = 30.0    # mm (triangle height in Y)
    thickness = 10.0 # mm (extrude in +Z)

    # Define a simple isosceles triangle in the XY plane
    pts = [
        (-side / 2, 0.0),
        ( side / 2, 0.0),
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

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00001977/gpt_generated.stl")