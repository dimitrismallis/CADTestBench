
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
    corner_fillet = 8.0

    # Sketch a rectangle on XY, fillet its corners, then extrude to make a 3D object
    final_result = (
        cq.Workplane("XY")
        .rect(length, width)
        .vertices()
        .fillet(corner_fillet)
        .extrude(thickness)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00681463/gpt_generated.stl")