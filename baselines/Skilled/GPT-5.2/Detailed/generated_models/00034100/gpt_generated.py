
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    L = 0.47368   # length (X)
    W = 0.31579   # width  (Y)
    H = 0.75      # height (Z)

    hole_d = 0.196206
    hole_r = hole_d / 2.0

    # "Top of the cylinder" is 0.146132 below the top surface.
    # We'll interpret this as a blind cut starting from the top face,
    # leaving 0.146132 of material at the bottom of the hole.
    hole_bottom_thickness = 0.146132
    hole_depth = H - hole_bottom_thickness

    slit_w = 0.007895
    slit_depth = 0.196132  # depth down from top surface

    # --- Base block (centered at origin) ---
    block = cq.Workplane("XY").box(L, W, H, centered=True)

    # --- Circular hole: centered at midpoint of top face, cut downward ---
    part = (
        block
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .circle(hole_r)
        .cutBlind(-hole_depth)  # negative = down into the part
    )

    # --- Slit: from top of hole to the shorter edge (Y edge), wire-cutter style ---
    # Place slit on the top face, centered in X, starting at the hole tangent (y=+hole_r)
    # and extending to the +Y outer edge (y=+W/2). Make it a thin rectangle and cut down.
    slit_len = (W / 2.0) - hole_r
    slit_center_y = (hole_r + (W / 2.0)) / 2.0

    part = (
        part
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .center(0, slit_center_y)
        .rect(slit_w, slit_len)
        .cutBlind(-slit_depth)
    )

    final_result = part
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00034100/gpt_generated.stl")