
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    length = 200.0          # "very long" rectangle length (X)
    width = 40.0            # rectangle width (Y)
    thickness = 6.0         # "slightly extrude" (Z)

    # Cutout: about 1/4 the length of the original
    cut_len = length * 0.25
    cut_wid = width * 0.35
    cut_depth = thickness   # through cut

    # Place cutout toward bottom-right of the top face:
    # right = +X, bottom = -Y
    margin_x = length * 0.05
    margin_y = width * 0.10
    cut_center_x = (length / 2.0) - (cut_len / 2.0) - margin_x
    cut_center_y = (-width / 2.0) + (cut_wid / 2.0) + margin_y

    base = cq.Workplane("XY").rect(length, width).extrude(thickness)

    result = (
        base
        .faces(">Z").workplane()
        .center(cut_center_x, cut_center_y)
        .rect(cut_len, cut_wid)
        .cutBlind(-cut_depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00997068/gpt_generated.stl")