
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as provided in prompt) ---
    horiz_len = 0.024896
    vert_curve_len = 0.752339
    extrude_depth = 0.018672

    # A small thickness for the "stroke" of the L so it becomes a closed profile
    # (prompt does not specify width; choose a reasonable small value relative to lengths)
    stroke_w = 0.06

    # Curvature control: lateral bulge of the vertical spline
    bulge_x = 0.08

    # Add a short straight continuation after the curved portion (prompt: "then continues with a straight line")
    straight_after = 0.18

    # --- Build an L-shaped centerline (open wire), then thicken it into a closed profile ---
    # Start at origin, go right for the short horizontal leg, then go up with a spline (slightly curved),
    # then continue straight up.
    x0, y0 = 0.0, 0.0
    x1, y1 = horiz_len, 0.0

    # Spline end point (top of curved section)
    x2, y2 = horiz_len, vert_curve_len

    # Straight continuation end point
    x3, y3 = horiz_len, vert_curve_len + straight_after

    # Control points for the spline to create a gentle curve in X while rising in Y
    # (kept simple and robust)
    spline_pts = [
        (x1 + bulge_x, vert_curve_len * 0.33),
        (x1 - bulge_x * 0.6, vert_curve_len * 0.70),
        (x2, y2),
    ]

    path = (
        cq.Workplane("XY")
        .moveTo(x0, y0)
        .lineTo(x1, y1)
        .spline(spline_pts)
        .lineTo(x3, y3)
        .wire()
    )

    # Thicken the open wire into a closed 2D profile, then extrude
    profile = path.offset2D(stroke_w / 2.0, kind="arc")

    final_result = profile.extrude(extrude_depth)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00995733/gpt_generated.stl")