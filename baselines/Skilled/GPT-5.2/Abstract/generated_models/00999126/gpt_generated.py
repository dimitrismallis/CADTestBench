
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    h = 20.0                 # rectangle height
    w = 3.0 * h              # rectangle width (3x height)
    depth = 5.0              # small extrusion depth

    # Cutouts (rectangular notches from left/right edges)
    cut_h = 0.5 * h          # cutout height
    right_cut_len = 6.0      # how far the right cutout goes into the part
    left_cut_len = 3.0 * right_cut_len  # left is 3x longer than right

    # --- Base solid ---
    base = cq.Workplane("XY").rect(w, h).extrude(depth)

    # --- Cutouts (cut from the top face through all) ---
    # Place cutout rectangles so they touch the left/right outer edges.
    cutouts = (
        base.faces(">Z").workplane()
        # left cutout center at x = -w/2 + left_cut_len/2
        .center(-w / 2 + left_cut_len / 2, 0).rect(left_cut_len, cut_h)
        # right cutout center at x = +w/2 - right_cut_len/2
        .center(w / 2 - left_cut_len / 2 + (left_cut_len - right_cut_len), 0)  # move to right cutout center
        .rect(right_cut_len, cut_h)
        .cutThruAll()
    )

    final_result = cutouts
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00999126/gpt_generated.stl")