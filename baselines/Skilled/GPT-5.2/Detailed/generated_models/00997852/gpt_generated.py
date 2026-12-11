
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    base_len = 1.5
    base_wid = 0.153061
    base_h   = 0.918367

    top_len = 1.43878
    top_wid = 0.841837  # interpreted as the other in-plane dimension (width)
    top_h   = 0.229592

    # --- Model ---
    base = cq.Workplane("XY").box(base_len, base_wid, base_h, centered=True)

    tier = (
        base
        .faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .rect(top_len, top_wid, centered=True)
        .extrude(top_h, combine=True)
    )

    final_result = tier
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00997852/gpt_generated.stl")