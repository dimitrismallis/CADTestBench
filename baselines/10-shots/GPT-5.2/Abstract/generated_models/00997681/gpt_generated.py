
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    length = 120.0   # long dimension (X)
    width  = 40.0    # short dimension (Y)
    height = 20.0    # extrusion (Z)
    fillet_r = 10.0  # corner radius for two corners on one long edge

    # Build a 2D profile: rectangle with two rounded corners on the same long edge (top edge, +Y)
    # We construct it explicitly with lines + arcs so only those two corners are rounded.
    x0, x1 = -length / 2.0, length / 2.0
    y0, y1 = -width / 2.0,  width / 2.0
    r = min(fillet_r, length / 2.0 - 1e-6, width / 2.0 - 1e-6)

    profile = (
        cq.Workplane("XY")
        .moveTo(x0, y0)                 # bottom-left
        .lineTo(x1, y0)                 # bottom edge
        .lineTo(x1, y1 - r)             # up right side to start of arc
        .radiusArc((x1 - r, y1), r)     # round top-right corner
        .lineTo(x0 + r, y1)             # along top edge to start of left arc
        .radiusArc((x0, y1 - r), r)     # round top-left corner
        .lineTo(x0, y0)                 # down left side
        .close()
    )

    final_result = profile.extrude(height)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00997681/gpt_generated.stl")