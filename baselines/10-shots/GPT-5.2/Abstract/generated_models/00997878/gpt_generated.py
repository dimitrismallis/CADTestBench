
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    H = 120.0                 # overall height of the block face
    W = 2.0 * H               # width is twice height
    depth = 0.25 * H          # extrusion depth

    # Hole sizing per prompt
    hole_w = (5.0 / 12.0) * W
    hole_h = (7.0 / 10.0) * H

    # Spacing between the two holes (a reasonable web thickness)
    gap = 0.10 * W            # distance between inner vertical edges of holes

    # Corner rounding for holes
    r = min(hole_w, hole_h) * 0.08  # ~8% of smaller hole dimension

    # Compute hole center positions (symmetric about vertical centerline x=0)
    cx = (gap / 2.0) + (hole_w / 2.0)
    hole_centers = [(-cx, 0.0), (cx, 0.0)]

    # --- Build ---
    result = (
        cq.Workplane("XY")
        # Outer rectangle
        .rect(W, H)
        # Cut two rounded-rectangle holes
        .pushPoints(hole_centers)
        .rect(hole_w, hole_h)
        .vertices()
        .fillet(r)
        .cutThruAll()
        # Extrude to depth (block thickness)
        .extrude(depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00997878/gpt_generated.stl")