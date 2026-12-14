
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    length = 120.0   # long dimension (X)
    width  = 40.0    # short dimension (Y)
    height = 12.0    # extrusion (Z)
    fillet_r = 10.0  # corner radius

    # 2D profile: rectangle with two rounded corners on ONE long edge (the +Y edge)
    # Corners rounded: top-left and top-right (i.e., (-L/2, +W/2) and (+L/2, +W/2))
    profile = (
        cq.Workplane("XY")
        .rect(length, width)
        .vertices(">Y")          # select the two vertices on the +Y (one of the longer edges)
        .fillet(fillet_r)        # round those two corners in the sketch
    )

    # Extrude to 3D
    final_result = profile.extrude(height)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00997681/gpt_generated.stl")