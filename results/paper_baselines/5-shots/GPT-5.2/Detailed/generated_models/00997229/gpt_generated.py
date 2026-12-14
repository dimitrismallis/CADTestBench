
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (units as given)
    L = 0.848067          # overall handle length between extreme ends
    W = 0.197368          # handle width
    d_small_end = 0.157782
    d_large_end = 0.196626
    d_hole_small = 0.094737
    d_hole_large = 0.094737

    # Extrusion thickness (not specified in prompt; choose a reasonable value)
    thickness = 0.06

    r_small = d_small_end / 2.0
    r_large = d_large_end / 2.0

    # Place end-circle centers so the overall end-to-end length is L
    # i.e., distance between centers = L - (r_small + r_large)
    center_dist = L - (r_small + r_large)
    x_small = -center_dist / 2.0
    x_large =  center_dist / 2.0

    # Build 2D profile:
    # - A central rectangle of width W spanning between circle centers
    # - Two end circles unioned to the rectangle (replaces the rectangle ends)
    profile = (
        cq.Workplane("XY")
        .rect(center_dist, W)
        .union(cq.Workplane("XY").center(x_small, 0).circle(r_small))
        .union(cq.Workplane("XY").center(x_large, 0).circle(r_large))
    )

    # Extrude to create the wrench body
    body = profile.extrude(thickness)

    # Cut the two end holes (through all)
    result = (
        body.faces(">Z").workplane()
        .pushPoints([(x_small, 0), (x_large, 0)])
        .hole(d_hole_small)  # same diameter for both per prompt
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00997229/gpt_generated.stl")