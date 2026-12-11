
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as provided) ---
    h = 0.6
    cyl_d = 1.498046
    cyl_r = cyl_d / 2.0

    hole_d = 0.748126
    hole_r = hole_d / 2.0

    channel_len = 0.188827
    channel_w = cyl_d / 2.0          # approx half the cylinder diameter
    channel_depth = h                # equal to cylinder height
    padding_from_edge = 0.142454     # distance from cylinder outer edge to channel inner face

    # --- Base cylinder ---
    base = cq.Workplane("XY").circle(cyl_r).extrude(h)

    # --- Center through-hole ---
    base = base.faces(">Z").workplane().hole(hole_d)

    # --- Rectangular channel attached to the outside ---
    # Place the channel as a rectangular prism extending outward in +X, centered in Y.
    # Its inner face is offset inward from the cylinder OD by `padding_from_edge`.
    inner_face_x = cyl_r - padding_from_edge
    channel_center_x = inner_face_x + channel_len / 2.0

    channel = (
        cq.Workplane("XY")
        .center(channel_center_x, 0)
        .rect(channel_len, channel_w)
        .extrude(channel_depth)
    )

    final_result = base.union(channel)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00672309/gpt_generated.stl")