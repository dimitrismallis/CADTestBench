
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    L = 0.848067          # overall length of handle rectangle
    W = 0.197368          # handle width
    d_small = 0.157782    # small end outer diameter
    d_large = 0.196626    # large end outer diameter
    hole_d = 0.094737     # both holes diameter

    thickness = 0.05      # extrusion thickness (not specified; choose a reasonable value)

    r_small = d_small / 2.0
    r_large = d_large / 2.0

    # Place circle centers at the rectangle ends
    x_left = -L / 2.0
    x_right = L / 2.0

    # Build 2D profile: rectangle + two end circles (union)
    profile = (
        cq.Workplane("XY")
        .rect(L, W)
        .union(cq.Workplane("XY").center(x_left, 0).circle(r_small))
        .union(cq.Workplane("XY").center(x_right, 0).circle(r_large))
    )

    # Extrude to 3D
    body = profile.extrude(thickness)

    # Cut holes through both circular ends
    result = (
        body.faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .pushPoints([(x_left, 0), (x_right, 0)])
        .hole(hole_d)
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00997229/gpt_generated.stl")