
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    L = 1.5
    W = 0.413793
    H = 0.031034

    cut_L = (L - 1.28276) / 2.0
    cut_W = W - 0.31034
    fillet_r = 0.025

    # Sanity guards (avoid invalid geometry)
    cut_L = max(cut_L, 0.001)
    cut_W = max(cut_W, 0.001)
    fillet_r = min(fillet_r, 0.49 * min(cut_L, cut_W))

    # --- Base plate ---
    plate = cq.Workplane("XY").rect(L, W).extrude(H)

    # --- Cutout sketch on top face ---
    # Place two rectangles symmetrically, aligned to the left/right edges of the plate.
    # Each cutout is centered in Y (so it is aligned with the long edges), and inset from
    # the left/right edge by half its own length (so its outer edge is flush with plate edge).
    x_left = -L / 2.0 + cut_L / 2.0
    x_right = L / 2.0 - cut_L / 2.0

    cutouts = (
        plate
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .pushPoints([(x_left, 0.0), (x_right, 0.0)])
        .rect(cut_L, cut_W)
        # Fillet only the two corners on the "inner" side of each cutout (toward the plate center),
        # i.e. the corners with x closest to 0. We do this by selecting vertices with |X| minimal.
        .vertices(cq.selectors.NearestToPointSelector((0.0,  W/2.0, 0.0))).fillet(fillet_r)
        .vertices(cq.selectors.NearestToPointSelector((0.0, -W/2.0, 0.0))).fillet(fillet_r)
        # Cut down through the plate (negative extrude)
        .cutBlind(H)
    )

    final_result = cutouts
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00998088/gpt_generated.stl")