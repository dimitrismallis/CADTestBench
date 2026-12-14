
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    base_len = 1.5
    base_wid = 0.153061
    base_hgt = 0.918367

    top_len = 1.43878
    top_wid = 0.841837  # using the provided "height" as the rectangle's other in-plane dimension
    top_hgt = 0.229592

    # Base block, centered on origin
    base = cq.Workplane("XY").box(base_len, base_wid, base_hgt, centered=True)

    # Smaller rectangle sketched on top face, centered, then extruded upward
    tier = (
        base.faces(">Z")
        .workplane(centerOption="CenterOfBoundBox")
        .rect(top_len, top_wid, centered=True)
        .extrude(top_hgt)
    )

    final_result = tier
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00997852/gpt_generated.stl")