
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions from prompt (units as provided)
    horiz_len = 0.024896          # small horizontal leg length
    spline_rise = 0.752339        # approximate vertical rise reached by the spline
    extra_straight = 0.080        # additional straight segment after the spline (not specified; kept small)
    depth = 0.018672              # extrusion depth

    # A small thickness for the L "stroke" so the sketch is a closed profile
    # (not specified; chosen to be proportional and printable)
    stroke = 0.020

    # Build a closed L-like profile using an offset polyline/spline approach:
    # - Bottom edge: short horizontal segment
    # - Right edge: vertical-ish spline, then straight line up
    # - Top edge: return left by stroke
    # - Left edge: go down to form the inner corner, then close
    x0, y0 = 0.0, 0.0
    x1, y1 = horiz_len, 0.0

    # Spline control points to create a slight curve in the vertical section.
    # Starts at end of horizontal section and rises to ~spline_rise.
    spline_pts = [
        (x1, y1),                              # start at end of horizontal
        (x1 + 0.010, spline_rise * 0.30),       # gentle outward bow
        (x1 - 0.006, spline_rise * 0.65),       # slight inward correction
        (x1, spline_rise),                      # end of curved portion
    ]

    y_top = spline_rise + extra_straight

    wp = cq.Workplane("XY")

    profile = (
        wp
        .moveTo(x0, y0)
        .lineTo(x1, y1)                         # short horizontal leg
        .spline(spline_pts[1:])                 # curved vertical section (CadQuery spline continues from current point)
        .lineTo(x1, y_top)                      # straight continuation
        .lineTo(x1 - stroke, y_top)             # top thickness
        .lineTo(x1 - stroke, stroke)            # down to inner corner height
        .lineTo(x0, stroke)                     # back to left side
        .close()
    )

    final_result = profile.extrude(depth)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00995733/gpt_generated.stl")