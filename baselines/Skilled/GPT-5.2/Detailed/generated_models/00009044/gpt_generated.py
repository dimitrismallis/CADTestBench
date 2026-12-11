
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    h = 0.375
    cyl_d = 1.5
    cut_d = 0.237219

    # --- Model ---
    final_result = (
        cq.Workplane("XY")
        .circle(cyl_d / 2.0)
        .extrude(h)
        .faces(">Z")
        .workplane()
        .hole(cut_d)  # through-hole cutout at center
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00009044/gpt_generated.stl")