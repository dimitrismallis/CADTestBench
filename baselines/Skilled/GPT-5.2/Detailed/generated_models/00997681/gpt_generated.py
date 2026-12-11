
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    length = 0.058594
    width  = 0.75
    height = 0.216797

    fillet_r = height - 0.1875  # per prompt

    # Build a 2D rectangle, fillet two corners on one of the longer edges (the width edge),
    # then extrude to the given height.
    #
    # We interpret "one of the longer edges" as one of the edges of length = width (0.75),
    # i.e. the top edge in the XY sketch (y = +width/2). Fillet its two end corners.
    profile = (
        cq.Workplane("XY")
        .rect(length, width)
        .vertices(">Y")          # the two vertices at y = +width/2 (ends of the top long edge)
        .fillet(fillet_r)
    )

    final_result = profile.extrude(height)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00997681/gpt_generated.stl")