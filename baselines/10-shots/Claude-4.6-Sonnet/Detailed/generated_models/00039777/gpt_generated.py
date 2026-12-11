
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    height = 0.103604
    length = 0.725228

    # Define the vertices of the pentagon-like shape
    v0 = (0, 0)
    v1 = (0.725228, 0)
    v2 = (0.932436, 0.725228 / 4 + 0.0155)
    v3 = (1.05676, 0.725228 / 2)
    v4 = (0.932436, 0.725228 - (0.725228 / 4 + 0.0155))
    v5 = (0.725228, 0.725228)
    v6 = (0, 0.725228)

    # Build the polygon using a wire
    pts = [v0, v1, v2, v3, v4, v5, v6]

    result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(height)
    )

    # Translate so the shape is centered and rotate for proper orientation
    # Center the shape around origin
    cx = 1.05676 / 2
    cy = 0.725228 / 2
    cz = height / 2

    result = result.translate((-cx, -cy, -cz))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00039777/gpt_generated.stl")