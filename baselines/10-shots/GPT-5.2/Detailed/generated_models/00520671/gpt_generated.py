
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (units as given)
    d1 = 1.5
    h1 = 0.06

    d2 = 0.75
    h2 = 0.375

    rect_len = 0.21   # along X
    rect_wid = 0.45   # along Y
    pad_from_outer_edge = 0.12

    r1 = d1 / 2.0
    r2 = d2 / 2.0

    # Base cylinder (centered on origin, extruded up from Z=0)
    base = (
        cq.Workplane("XY")
        .circle(r1)
        .extrude(h1)
    )

    # Second (taller) center cylinder
    center_cyl = (
        cq.Workplane("XY")
        .circle(r2)
        .extrude(h2)
    )

    # Union them (resulting part has a taller boss in the middle)
    result = base.union(center_cyl)

    # Cut rectangle from the first cylinder region (i.e., through the base height)
    # Place rectangle on +X side of the center cylinder, with its right edge
    # pad_from_outer_edge away from the outer edge of the base cylinder.
    #
    # Outer edge at +X is x = r1. With padding, rectangle right edge is at x = r1 - pad.
    # Rectangle center x is then: x_center = x_right - rect_len/2
    x_right = r1 - pad_from_outer_edge
    x_center = x_right - rect_len / 2.0

    cut = (
        cq.Workplane("XY")
        .center(x_center, 0.0)
        .rect(rect_len, rect_wid)
        .extrude(h1)  # only cut through the first cylinder's height
    )

    final_result = result.cut(cut)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00520671/gpt_generated.stl")