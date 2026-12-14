
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    L = 0.70588
    W = 0.40809
    H = 0.22059
    r = 0.08

    # Create box centered on origin, fillet vertical edges, then move so base is on Z=0
    final_result = (
        cq.Workplane("XY")
        .box(L, W, H, centered=(True, True, True))
        .edges("|Z")
        .fillet(r)
        .translate((0, 0, H / 2.0))
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00004154/gpt_generated.stl")