
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    L = 0.47368   # length (X)
    W = 0.31579   # width  (Y)  -> "shorter edge" means the +/-Y sides
    H = 0.75      # height (Z)

    hole_d = 0.196206
    hole_r = hole_d / 2.0

    top_offset = 0.146132                 # top of (cutting) cylinder is this far below top face
    hole_cut_depth = H                    # ensure the hole goes through the block

    slit_w = 0.007895
    slit_depth = 0.196132                 # from top surface downward

    # --- Base block ---
    block = cq.Workplane("XY").box(L, W, H, centered=True)

    # --- Circular hole ---
    # Place the circle on a plane located (H/2 - top_offset) in Z (i.e., below the top face),
    # then cut downward (negative extrude) through the block.
    z_hole_plane = (H / 2.0) - top_offset
    block = (
        block
        .workplane(offset=z_hole_plane)
        .circle(hole_r)
        .cutBlind(-hole_cut_depth)
    )

    # --- Slit ("wire-cutter" look): a thin rectangular cut from the hole to the shorter edge (+Y) ---
    # The slit runs in +Y from the hole edge (at y = +hole_r) to the outer edge (y = +W/2),
    # centered on X=0, and cuts from the top surface down by slit_depth.
    slit_len = (W / 2.0) - hole_r
    if slit_len <= 0:
        slit_len = 1e-6  # safety in case of degenerate dimensions

    # Center of the slit rectangle in Y is halfway between y=hole_r and y=W/2
    slit_center_y = (hole_r + (W / 2.0)) / 2.0

    block = (
        block
        .faces(">Z").workplane()
        .center(0, slit_center_y)
        .rect(slit_w, slit_len, centered=True)
        .cutBlind(-slit_depth)
    )

    final_result = block
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00034100/gpt_generated.stl")