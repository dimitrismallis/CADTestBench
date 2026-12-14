
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    # Trapezoid 1 (main)
    b1 = 1.11043      # base length
    t1 = 0.55953      # top length
    h1 = 0.625913     # height
    w1 = 1.0011       # extrusion width (along +Z)

    # Trapezoid 2 (attached)
    b2 = 1.27908
    t2 = 0.619642
    h2 = 0.75
    w2 = 0.201835

    # Helper to build a right trapezoid in the XY plane with:
    # - bottom base on y=0 from x=0..base
    # - left side vertical (right trapezoid)
    # - top base on y=height from x=0..top
    # Then extrude along +Z by width.
    def right_trapezoid_prism(base_len, top_len, height, width) -> cq.Workplane:
        pts = [
            (0.0, 0.0),
            (base_len, 0.0),
            (top_len, height),
            (0.0, height),
        ]
        return (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(width)
        )

    solid1 = right_trapezoid_prism(b1, t1, h1, w1)
    solid2 = right_trapezoid_prism(b2, t2, h2, w2)

    # Attach solid2 to the right slanted side of solid1.
    # We'll rotate solid2 180° about Z so its slanted side "faces" the opposite way,
    # then translate it so its left vertical side sits on x=b1 (right edge of solid1 base),
    # and align bottoms at y=0 and z=0.
    #
    # After rotation by 180° around Z:
    # solid2 x-range becomes [-b2, 0]. Translate by (b1 + b2) to make x-range [b1, b1+b2],
    # so the vertical side at x=0 maps to x=b1+b2; but the vertical side is at x=0 in original.
    # To place the vertical side onto x=b1, translate by +b1 (after rotation) instead.
    # Let's compute explicitly:
    # Original vertical side is at x=0. After 180° rotation, it is still at x=0 (since x->-x).
    # So translate by +b1 to put it at x=b1.
    #
    # We also nudge it slightly into the main body (negative x) by a tiny overlap to ensure union robustness.
    overlap = 1e-3

    solid2_attached = (
        solid2
        .rotate((0, 0, 0), (0, 0, 1), 180)         # flip in XY to make it "attach" on the side
        .translate((b1 - overlap, 0.0, 0.0))       # place its vertical side near x=b1
    )

    final_result = solid1.union(solid2_attached)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00523882/gpt_generated.stl")