
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions
    L = 0.982759
    W = 0.124138
    cut_L = 0.444828
    H = 0.827586

    # Build the 2D profile:
    # - Start with a main rectangle (not centered) so "bottom left/right corners" are well-defined.
    # - Cut two rectangles from the bottom-left and bottom-right corners.
    profile = (
        cq.Workplane("XY")
        .rect(L, W, centered=False)
        .cut(
            cq.Workplane("XY")
            .rect(cut_L, W, centered=False)
            .translate((0, 0, 0))  # bottom-left cut
        )
        .cut(
            cq.Workplane("XY")
            .rect(cut_L, W, centered=False)
            .translate((L - cut_L, 0, 0))  # bottom-right cut
        )
    )

    # Extrude to 3D
    solid = profile.extrude(H)

    # Translate:
    # - Center w.r.t. width: move in Y by -W/2 (since centered=False starts at y=0..W)
    # - Adjust height by +0.077586 in Z
    result = solid.translate((0, -W / 2.0, 0.077586))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00984234/gpt_generated.stl")