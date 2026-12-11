
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    thickness = 10.0  # extrusion height (Z)
    scale = 20.0      # overall size scaling for the 2D heart

    # Classic parametric heart curve (2D), then make a closed wire and extrude.
    # x(t) = 16 sin^3(t)
    # y(t) = 13 cos(t) - 5 cos(2t) - 2 cos(3t) - cos(4t)
    n = 400
    ts = np.linspace(0.0, 2.0 * math.pi, n, endpoint=False)

    pts = []
    for t in ts:
        x = 16.0 * (math.sin(t) ** 3)
        y = 13.0 * math.cos(t) - 5.0 * math.cos(2.0 * t) - 2.0 * math.cos(3.0 * t) - 1.0 * math.cos(4.0 * t)
        pts.append((x * scale / 16.0, y * scale / 16.0))  # normalize by 16 to keep scale intuitive

    heart = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(thickness)
    )

    final_result = heart
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00857821/gpt_generated.stl")