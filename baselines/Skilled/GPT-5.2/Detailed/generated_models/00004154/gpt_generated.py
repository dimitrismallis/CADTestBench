
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    length = 0.70588
    width  = 0.40809
    height = 0.22059
    fillet_r = 0.08

    # --- Build box (centered at origin by default) and fillet vertical edges ---
    box = (
        cq.Workplane("XY")
        .box(length, width, height, centered=True)
        .edges("|Z")
        .fillet(fillet_r)
    )

    # --- Translate so the base (bottom face) is centered at the origin (0,0,0) ---
    # With centered=True, bottom face is at z = -height/2, so shift up by height/2.
    final_result = box.translate((0, 0, height / 2.0))

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00004154/gpt_generated.stl")