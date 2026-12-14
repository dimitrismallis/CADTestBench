
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    L = 1.05964
    W = 0.56859
    H = 0.26362

    cut_L = 0.206758          # given (approx 1/4 of original length)
    cut_W = W                 # same width as original
    cut_H = 0.186082          # given (approx 3/4 of original height)

    # Main rectangular prism (centered on origin)
    base = cq.Workplane("XY").box(L, W, H)

    # Cut-out from the right side:
    # Place the cut box so its right face aligns with the base's right face (+X),
    # and sit it on the bottom face (-Z) so it removes the lower portion.
    cut_box = (
        cq.Workplane("XY")
        .transformed(offset=(L / 2 - cut_L / 2, 0, -H / 2 + cut_H / 2))
        .box(cut_L, cut_W, cut_H)
    )

    final_result = base.cut(cut_box)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00031637/gpt_generated.stl")