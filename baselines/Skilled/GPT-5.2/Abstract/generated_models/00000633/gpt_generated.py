
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    rect_length = 60.0
    rect_width  = 40.0
    thickness   = 5.0
    hole_diam   = 20.0

    # --- Model: rectangular plate with centered through-hole ---
    final_result = (
        cq.Workplane("XY")
        .box(rect_length, rect_width, thickness, centered=(True, True, False))  # bottom on Z=0
        .faces(">Z").workplane()
        .hole(hole_diam)  # through-hole
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00000633/gpt_generated.stl")