
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (units as provided)
    L = 1.49973        # overall length
    W = 0.16071        # width
    T = 0.05357        # extrusion thickness
    hole_d = 0.080357  # hole diameter

    r_end = W / 2.0
    # Hole centers placed at the centers of the semicircular ends
    hole_x = (L / 2.0) - r_end

    # Create "capsule" (rectangle + semicircular ends), then extrude
    base = (
        cq.Workplane("XY")
        .rect(L - W, W)     # center rectangle portion
        .extrude(T)
        .edges("|Z")        # vertical edges
        .fillet(r_end)      # fillet makes semicircular ends in plan view
    )

    # Add two through holes near center of each rounded end
    result = (
        base.faces(">Z")
        .workplane()
        .pushPoints([(-hole_x, 0.0), (hole_x, 0.0)])
        .hole(hole_d)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00032961/gpt_generated.stl")