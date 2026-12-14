
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (units as given)
    L = 0.525   # rectangle length (X)
    W = 0.75    # extrusion width (Y)
    H = 0.1125  # rectangle height / trapezium height (Z in sketch plane)

    # Trapezium parameters (in XZ sketch)
    b_long = L      # longer base
    b_short = 0.3   # shorter base
    t_h = H         # trapezium height

    # Build a single 2D profile on the XZ plane, then extrude along +Y by W.
    # The rectangle spans:
    #   X: [-L/2, +L/2], Z: [0, H]
    # The trapezium attaches to the rectangle along the top edge Z=H, with its
    # smaller base coincident with that top edge, centered in X.
    #
    # Trapezium vertices (clockwise), attached at z=H:
    #   top (short) base: from x=-b_short/2 to +b_short/2 at z=H
    #   bottom (long) base: from x=-b_long/2 to +b_long/2 at z=H+t_h
    trap_pts = [
        (-b_short / 2.0, H),           # top-left (attached to rectangle)
        ( b_short / 2.0, H),           # top-right
        ( b_long  / 2.0, H + t_h),     # bottom-right (farther "up")
        (-b_long  / 2.0, H + t_h),     # bottom-left
    ]

    # Rectangle profile in XZ (centered in X, sits on Z=0)
    rect_profile = cq.Workplane("XZ").rect(L, H, centered=True).translate((0, H/2.0))

    # Trapezium profile in XZ (already positioned to attach along Z=H)
    trap_profile = cq.Workplane("XZ").polyline(trap_pts).close()

    # Union 2D profiles, then extrude by width W along Y, centered about Y=0
    final_result = (
        rect_profile
        .union(trap_profile)
        .extrude(W, both=True)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00681760/gpt_generated.stl")