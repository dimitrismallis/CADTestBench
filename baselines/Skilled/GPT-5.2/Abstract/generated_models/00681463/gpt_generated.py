
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    length = 80.0
    width = 50.0
    thickness = 10.0
    fillet_r = 8.0

    # Create a rounded-rectangle profile by filleting the 2D rectangle corners,
    # then extrude into a 3D rectangular object.
    final_result = (
        cq.Workplane("XY")
        .rect(length, width)
        .vertices()
        .fillet(fillet_r)
        .extrude(thickness)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00681463/gpt_generated.stl")