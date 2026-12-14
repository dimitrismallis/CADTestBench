
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    length = 1.49973
    width = 0.16071
    thickness = 0.05357

    hole_d = 0.080357

    # For a "capsule" (rectangle + semicircular ends), end radius is half the width
    r = width / 2.0

    # Hole centers near the centers of the semicircular ends
    # The semicircle centers lie at x = +/- (length/2 - r), y = 0
    hole_x = (length / 2.0) - r
    hole_pts = [(-hole_x, 0.0), (hole_x, 0.0)]

    # --- Build model ---
    base = (
        cq.Workplane("XY")
        .slot2D(length, width)          # rectangle with semicircular ends
        .extrude(thickness)
    )

    final_result = (
        base
        .faces(">Z").workplane()
        .pushPoints(hole_pts)
        .hole(hole_d)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00032961/gpt_generated.stl")