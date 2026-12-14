
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    rect_len = 80.0   # longer side (X)
    rect_wid = 40.0   # shorter side (Y)
    rect_thk = 12.0   # extrusion height (Z)

    semi_radius = 15.0
    cut_depth = rect_thk  # through cut; reduce if you want a pocket

    # --- Base rectangular solid ---
    base = cq.Workplane("XY").rect(rect_len, rect_wid).extrude(rect_thk)

    # --- Semi-circular cutout sketch on the top face ---
    # Place the semicircle so its flat edge (diameter) lies on the longer side of the rectangle.
    # Here we put the diameter along the top long edge (Y = +rect_wid/2), centered in X.
    top = base.faces(">Z").workplane()

    # Create a semicircle by taking a full circle and splitting it with a diameter line,
    # then selecting the half that lies "inside" the rectangle (toward -Y).
    semi_profile = (
        top
        .center(0, rect_wid / 2.0)          # circle center on the long edge
        .circle(semi_radius)
        .split(keepTop=False)               # keep the half below the split line (toward -Y)
    )

    # --- Cut the semicircle down into the block ---
    result = semi_profile.cutBlind(-cut_depth)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00995759/gpt_generated.stl")