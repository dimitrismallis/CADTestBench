
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions
    L = 0.647727
    W = 0.051136
    H = 0.025568

    sq_len = L / 16.0                 # ~0.040483
    sq_wid = W                        # same as rectangle width
    sq_h = H / 3.0                    # ~0.008523

    # Base long rectangular solid (centered on origin)
    base = cq.Workplane("XY").box(L, W, H, centered=True)

    # Two small "squares" (rectangles) centered on the shorter edges (±X ends),
    # sharing the same Y-center and sitting on top of the base.
    x_off = (L / 2.0) - (sq_len / 2.0)

    tabs = (
        cq.Workplane("XY")
        .workplane(offset=H / 2.0)  # top face of the base (z = +H/2)
        .pushPoints([(x_off, 0.0), (-x_off, 0.0)])
        .rect(sq_len, sq_wid, centered=True)
        .extrude(sq_h, combine=True)
    )

    final_result = base.union(tabs)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00672272/gpt_generated.stl")