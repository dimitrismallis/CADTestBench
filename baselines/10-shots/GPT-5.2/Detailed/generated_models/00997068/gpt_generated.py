
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Base dimensions (units as provided)
    L = 0.00875   # length (X)
    W = 0.74801   # width  (Y)
    H = 0.03125   # height (Z)

    # Cutout dimensions and placement
    cut_w = 0.1625   # cutout width along Y
    cut_h = 0.0125   # cutout height along Z (depth of cut from bottom)
    x_from_left = 0.01875  # position from left edge along X (used as cutout length along X)

    # Build base solid (centered about origin)
    base = cq.Workplane("XY").box(L, W, H, centered=True)

    # Cut a rectangular pocket from the bottom face, near the "right" side in Y.
    # The cutout spans from x = (-L/2 + x_from_left) to x = (+L/2),
    # i.e., its length along X is (L - x_from_left). It is located at the bottom-right in Y.
    cut_len_x = max(L - x_from_left, 0)

    # Center of the cutout on the bottom face
    cut_center_x = (-L / 2) + x_from_left + cut_len_x / 2
    cut_center_y = (W / 2) - cut_w / 2  # towards +Y edge (right side)

    result = (
        base
        .faces("<Z").workplane()
        .center(cut_center_x, cut_center_y)
        .rect(cut_len_x, cut_w)
        .cutBlind(cut_h)
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00997068/gpt_generated.stl")