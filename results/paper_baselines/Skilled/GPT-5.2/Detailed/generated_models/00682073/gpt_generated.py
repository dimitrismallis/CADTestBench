
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    L = 0.75   # overall length (X)
    W = 0.5    # overall width  (Y)
    H = 0.75   # overall height (Z)

    cut_L = 0.25   # cutout length (X)
    cut_W = 0.5    # cutout width  (Y) - matches full width to open the "U"
    cut_depth = 0.25  # cut depth into the block (Z)

    # Base block
    base = cq.Workplane("XY").box(L, W, H, centered=True)

    # Cutout: centered in X, spans full Y, aligned to the top face and cut downward
    result = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .rect(cut_L, cut_W, centered=True)
        .cutBlind(-cut_depth)
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00682073/gpt_generated.stl")