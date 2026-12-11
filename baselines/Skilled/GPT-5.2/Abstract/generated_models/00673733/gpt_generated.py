
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    r_outer = 30.0          # outer radius of the crescent (mm)
    r_inner = 24.0          # inner "cut" radius (mm)
    inner_offset_x = 10.0   # offset of inner circle to create the crescent (mm)
    thickness = 8.0         # extrusion thickness (mm)

    # --- Build 2D crescent profile (outer disk minus offset inner disk) ---
    # Use a Sketch for robust 2D boolean, then extrude.
    crescent_sk = (
        cq.Sketch()
        .circle(r_outer)                              # additive outer circle
        .circle(r_inner, mode="s").moved(inner_offset_x, 0)  # subtract inner circle, shifted in +X
    )

    # --- Extrude to 3D ---
    final_result = (
        cq.Workplane("XY")
        .placeSketch(crescent_sk)
        .extrude(thickness)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00673733/gpt_generated.stl")