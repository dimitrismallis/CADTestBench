
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    # Base block
    base_w = 90.0   # larger side in XY
    base_h = 45.0   # smaller side in XY
    base_t = 20.0   # extrusion height (+Z)

    # Cutout rectangle: larger side ~ 2/3 of base_w, centered, attached to top edge
    cut_w = (2.0 / 3.0) * base_w
    cut_h = 28.0    # depth of the U opening in Y (must be < base_h)
    cut_through = True  # through-cut to make a U-shaped profile

    # --- Build base solid ---
    result = (
        cq.Workplane("XY")
        .rect(base_w, base_h)
        .extrude(base_t)
    )

    # --- Create cutout sketch on the top face and cut ---
    # Place the cutout rectangle centered in X, and shifted in +Y so its top edge
    # coincides with the base rectangle's top edge (Y = +base_h/2).
    cut_center_y = (base_h / 2.0) - (cut_h / 2.0)

    result = (
        result
        .faces(">Z").workplane()
        .center(0, cut_center_y)
        .rect(cut_w, cut_h)
        .cutThruAll() if cut_through else result.cutBlind(base_t)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00682073/gpt_generated.stl")