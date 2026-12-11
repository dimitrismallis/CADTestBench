
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    outer_len = 1.5
    outer_wid = 1.5
    height = 0.0255

    inner_len = 0.12
    inner_wid = 0.24

    # --- Model ---
    # Create the outer square plate, then cut a centered rectangular through-opening
    final_result = (
        cq.Workplane("XY")
        .box(outer_len, outer_wid, height, centered=True)
        .faces(">Z").workplane()
        .rect(inner_len, inner_wid)
        .cutThruAll()
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00037161/gpt_generated.stl")