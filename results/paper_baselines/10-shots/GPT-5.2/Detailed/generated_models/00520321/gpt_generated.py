
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as provided) ---
    L = 1.23418
    W = 0.617188
    H = 0.75

    cyl_h = 0.140625
    cyl_d = 0.380469
    cyl_r = cyl_d / 2.0

    pad_len_edge = 0.118359  # padding from each end along the length (X)

    # Compute symmetric cylinder center positions along X
    # Keep cylinder fully within length with the specified edge padding:
    # distance from each end to cylinder outer edge = pad_len_edge
    # => center offset from end = pad_len_edge + radius
    x_offset = (L / 2.0) - (pad_len_edge + cyl_r)
    x_positions = (-x_offset, x_offset)

    # Base prism, centered on origin
    base = cq.Workplane("XY").box(L, W, H, centered=True)

    # Cylinders on the bottom face, extruding downward so they are attached to the base
    studs_bottom = (
        base.faces("<Z")
        .workplane()
        .pushPoints([(x, 0.0) for x in x_positions])
        .circle(cyl_r)
        .extrude(-cyl_h)
    )

    final_result = studs_bottom
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00520321/gpt_generated.stl")