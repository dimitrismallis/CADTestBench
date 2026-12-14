
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    n = 5
    outer_r = 30.0
    inner_r = 13.0
    height = 10.0

    # Make each vertex have a slightly different angle by perturbing the
    # nominal equally-spaced angles. (Deterministic, no randomness.)
    # There are 2*n vertices in a classic star (outer/inner alternating).
    base_step = math.pi / n  # 180/n degrees between consecutive vertices
    # Small per-vertex angular offsets (radians), alternating sign/magnitude
    offsets = [0.0, 0.03, -0.02, 0.04, -0.03, 0.02, -0.04, 0.01, -0.01, 0.025]

    pts = []
    for i in range(2 * n):
        r = outer_r if (i % 2 == 0) else inner_r
        a = i * base_step + offsets[i]
        pts.append((r * math.cos(a), r * math.sin(a)))

    # --- Build: sketch (2D wire) then extrude ---
    star = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(height)
    )

    final_result = star
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00681589/gpt_generated.stl")