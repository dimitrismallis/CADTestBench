
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    width = 0.333333
    height = 0.083333
    length = 0.75 - height  # = 0.666667

    # L-profile: outer rectangle (length x width) with an inner cutout
    # that leaves two legs of thickness = height.
    # This makes an "L" in the XY plane, then we extrude in +Z by "height".
    outer_L = (length, width)
    inner_cut = (length - height, width - height)

    result = (
        cq.Workplane("XY")
        .rect(outer_L[0], outer_L[1])
        .rect(inner_cut[0], inner_cut[1])  # second rect becomes an inner wire (cutout)
        .extrude(height)
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00996329/gpt_generated.stl")