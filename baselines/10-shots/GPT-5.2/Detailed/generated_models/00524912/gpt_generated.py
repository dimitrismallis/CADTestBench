
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    L_big = 0.416808
    W_big = 0.033235
    H_big = 0.75

    L_small = 0.211685
    W_small = 0.065736
    H_small = 0.411987

    padding = 0.0065309  # offset along Z from the base of the larger part

    # --- Larger rectangle ("door"): lies in XY, extruded +Z ---
    big = (
        cq.Workplane("XY")
        .rect(L_big, W_big)
        .extrude(H_big)
    )

    # --- Smaller rectangle ("hinge"): start in YZ, extruded +X, then rotate 90° about Z ---
    # In YZ: Y dimension = length, Z dimension = width; extrusion height along X = H_small.
    small = (
        cq.Workplane("YZ")
        .rect(L_small, W_small)
        .extrude(H_small)
        .rotate((0, 0, 0), (0, 0, 1), 90)  # requested 90° about Z
    )

    # Translate the small part so it:
    # - shares the same overall center (in X,Y) as the large part
    # - is connected along one edge of the big rectangle (attach to +Y edge of big)
    # - is lifted from Z=0 by 'padding'
    #
    # After rotation, the small part's extent along Y is H_small (because it was extruded along X),
    # so to make its -Y face coincide with the big part's +Y face:
    #   centerY_small = (W_big/2) + (H_small/2)
    y_attach = (W_big / 2.0) + (H_small / 2.0)

    # Align bottom in Z to padding (small is centered in Z by default, thickness W_small):
    z_lift = padding + (W_small / 2.0)

    small = small.translate((0.0, y_attach, z_lift))

    final_result = big.union(small)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00524912/gpt_generated.stl")