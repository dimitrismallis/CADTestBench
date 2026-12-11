
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Base block: 0.75 (X) x 0.5 (Y) extruded to 0.75 (Z)
    base_len = 0.75
    base_wid = 0.5
    base_h = 0.75

    # Cutout rectangle: 0.25 (X) x 0.5 (Y) cut depth 0.25 from the top face
    cut_len = 0.25
    cut_wid = 0.5
    cut_depth = 0.25

    result = (
        cq.Workplane("XY")
        .rect(base_len, base_wid)
        .extrude(base_h)
        # Cutout positioned centered in X and Y, starting from top face
        .faces(">Z").workplane()
        .rect(cut_len, cut_wid)
        .cutBlind(-cut_depth)
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00682073/gpt_generated.stl")