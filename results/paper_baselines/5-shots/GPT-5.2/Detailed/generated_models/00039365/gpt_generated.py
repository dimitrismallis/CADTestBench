
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters from prompt ---
    pts = [(0.6147, 0.0), (1.500795, 0.0), (0.886095, 0.354438), (0.0, 0.354438)]
    height = 0.425326

    hole_w = 0.306589
    hole_h = 0.25874

    # --- Base solid: extruded parallelogram ---
    base = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(height)
    )

    # --- Compute centroid of the parallelogram for central alignment of the hole ---
    # Using the polygon centroid formula for a simple polygon.
    x = np.array([p[0] for p in pts] + [pts[0][0]])
    y = np.array([p[1] for p in pts] + [pts[0][1]])
    cross = x[:-1] * y[1:] - x[1:] * y[:-1]
    area2 = cross.sum()
    cx = ((x[:-1] + x[1:]) * cross).sum() / (3.0 * area2)
    cy = ((y[:-1] + y[1:]) * cross).sum() / (3.0 * area2)

    # --- Cut: rectangular (square-shaped per prompt) through-hole, centered in the parallelogram ---
    result = (
        base
        .faces(">Z").workplane()
        .center(cx, cy)
        .rect(hole_w, hole_h)
        .cutThruAll()
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00039365/gpt_generated.stl")