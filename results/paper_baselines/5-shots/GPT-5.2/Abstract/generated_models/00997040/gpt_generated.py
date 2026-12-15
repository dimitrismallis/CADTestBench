
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    w = 10.0                 # width of the thin base rectangle
    h = w / 20.0             # minimal height (~1/20th width)
    s1 = w / 2.0             # first square side (~half the rectangle width)
    s2 = s1 * 0.85           # second square slightly smaller
    depth = 20.0 * w         # extrusion depth (~20x rectangle width)

    # --- Build a closed 2D side profile (in XY), then extrude along +Z ---
    # Coordinate layout:
    # Base rectangle: from (0,0) to (w,h)
    # Square 1: bottom-right at (w,h), bottom-left on x = w/2  => spans x=[w-s1, w], y=[h, h+s1]
    # Square 2: bottom-right at (w, h+s1), spans x=[w-s2, w], y=[h+s1, h+s1+s2]
    #
    # The union of these three rectangles is a single closed profile.

    base = cq.Workplane("XY").rect(w, h, centered=False)

    sq1 = (
        cq.Workplane("XY")
        .moveTo(w - s1, h)
        .rect(s1, s1, centered=False)
    )

    sq2 = (
        cq.Workplane("XY")
        .moveTo(w - s2, h + s1)
        .rect(s2, s2, centered=False)
    )

    profile = base.union(sq1).union(sq2)

    final_result = profile.extrude(depth)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00997040/gpt_generated.stl")