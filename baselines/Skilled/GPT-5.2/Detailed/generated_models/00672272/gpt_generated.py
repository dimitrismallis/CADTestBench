
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    L = 0.647727
    W = 0.051136
    H = 0.025568

    sq_len = L / 16.0                 # ~0.040483
    sq_h   = H / 3.0                  # ~0.008523

    # Base long rectangular prism (centered on origin)
    base = cq.Workplane("XY").box(L, W, H, centered=True)

    # Two small "squares" (actually rectangles: sq_len x W) centered on the short edges (±L/2)
    # Place them on the top face, centered in Y, and extrude upward by sq_h.
    squares = (
        base.faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .pushPoints([(-L / 2.0, 0.0), (L / 2.0, 0.0)])
        .rect(sq_len, W)
        .extrude(sq_h, combine=True)
    )

    final_result = squares
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00672272/gpt_generated.stl")