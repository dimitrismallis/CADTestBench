
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    side = 40.0          # overall width/height of the square (mm)
    corner_r = 6.0       # corner radius (mm)
    height = 12.0        # extrusion height (mm)

    # --- Model ---
    # Create a square profile, fillet its corners, then extrude
    final_result = (
        cq.Workplane("XY")
        .rect(side, side)
        .vertices()
        .fillet(corner_r)
        .extrude(height)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00521969/gpt_generated.stl")