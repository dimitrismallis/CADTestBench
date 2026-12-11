
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    L = 0.982759   # main rectangle length (X)
    W = 0.124138   # main rectangle width  (Y)
    cut_L = 0.444828  # corner cut length (X)
    H = 0.827586   # extrusion height (Z)

    # Height adjustment requested
    z_adjust = 0.077586

    # Build a 2D profile: main rectangle minus two corner rectangles
    # Use centered=False so the base sketch spans from (0,0) to (L,W),
    # making "bottom-left" and "bottom-right" unambiguous.
    profile = (
        cq.Workplane("XY")
        .rect(L, W, centered=False)
        # subtract bottom-left cut
        .rect(cut_L, W, centered=False, mode="s")
        # subtract bottom-right cut (shift in +X by L-cut_L)
        .center(L - cut_L, 0)
        .rect(cut_L, W, centered=False, mode="s")
    )

    # Extrude to 3D
    solid = profile.extrude(H)

    # Translate:
    # - center with respect to width (Y): move by -W/2
    # - "adjust its height" by +0.077586 in Z
    final_result = solid.translate((0, -W / 2.0, z_adjust))

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00984234/gpt_generated.stl")