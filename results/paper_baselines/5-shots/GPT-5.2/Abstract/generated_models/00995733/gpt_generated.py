
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    thickness = 12.0          # extrusion thickness in Z
    leg_w = 18.0              # constant "stroke" width of the L
    vert_h = 90.0             # vertical leg height (dominant)
    horiz_len = 35.0          # horizontal leg length (significantly smaller)
    curve_bulge = 10.0        # how much the vertical leg bows outward (+X)

    # Build an L-like centerline with a slightly curved vertical segment,
    # then create a constant-width profile around it and extrude.
    # Coordinate system: XY sketch, +Z up.
    x0 = 0.0
    y0 = 0.0
    y_top = vert_h

    # Curved vertical centerline: quadratic Bezier from (0,0) to (0,vert_h)
    # with a control point bulging in +X.
    p0 = (x0, y0)
    p1 = (curve_bulge, vert_h * 0.55)
    p2 = (x0, y_top)

    # Horizontal centerline from the top of the vertical leg to the right
    p3 = (horiz_len, y_top)

    wire = (
        cq.Workplane("XY")
        .moveTo(*p0)
        .spline([p1, p2])      # curved vertical segment
        .lineTo(*p3)           # short horizontal segment
        .wire()
    )

    # Create a constant-width "L" by offsetting the centerline into a closed profile
    profile = wire.offset2D(leg_w / 2.0, kind="arc").close()

    # Extrude into 3D
    final_result = profile.extrude(thickness)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00995733/gpt_generated.stl")