
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    base_len = 80.0
    base_wid = 50.0
    base_h   = 15.0

    top_len  = 60.0
    top_wid  = 35.0
    top_h    = 12.0

    # --- Model ---
    base = (
        cq.Workplane("XY")
        .rect(base_len, base_wid)
        .extrude(base_h)
    )

    tiered = (
        base
        .faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .rect(top_len, top_wid)
        .extrude(top_h)
    )

    final_result = tiered
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00997852/gpt_generated.stl")