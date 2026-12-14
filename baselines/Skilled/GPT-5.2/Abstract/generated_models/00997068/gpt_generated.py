
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    L = 200.0   # overall length (X) - "very long"
    W = 40.0    # overall width  (Y)
    T = 6.0     # slight extrusion thickness (Z)

    cut_len = L * 0.25   # about 1/4 the length
    cut_w   = W * 0.35   # small-ish cutout width
    cut_d   = T * 0.8    # cut depth (not thru), adjust as desired

    margin_x = 8.0
    margin_y = 6.0

    # --- Base solid: long rectangle, slightly extruded ---
    base = cq.Workplane("XY").rect(L, W).extrude(T)

    # --- Cutout: bottom-right area on the top face ---
    # "bottom" -> -Y, "right" -> +X in the XY plane
    cut_center_x = (L / 2) - (cut_len / 2) - margin_x
    cut_center_y = (-W / 2) + (cut_w / 2) + margin_y

    result = (
        base
        .faces(">Z").workplane()
        .center(cut_center_x, cut_center_y)
        .rect(cut_len, cut_w)
        .cutBlind(-cut_d)  # cut downward into the part
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00997068/gpt_generated.stl")