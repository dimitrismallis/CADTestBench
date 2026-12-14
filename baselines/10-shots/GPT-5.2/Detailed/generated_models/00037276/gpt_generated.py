
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Given dimensions
    d_big = 0.485133
    d_small = 0.157385
    total_length = 0.993343
    extrude_w = 0.243343

    r_big = d_big / 2.0
    r_small = d_small / 2.0

    # Center-to-center separation along X:
    # "difference between total length and the sum of the radii"
    # (as described in the prompt)
    c2c = total_length - (r_big + r_small)

    # Place big at origin, small to the right
    C1 = np.array([0.0, 0.0])
    C2 = np.array([c2c, 0.0])

    # Construct the two *external* common tangents between circles.
    # For centers aligned along X, the tangent points can be obtained by:
    # offset = (r1 - r2) in Y direction for the tangent line in the shifted space.
    dx = c2c
    dr = r_big - r_small

    # Guard against invalid geometry
    # Need dx > |dr| for real tangents
    if dx <= abs(dr):
        dx = abs(dr) + 1e-6

    # Angle between centerline and the radius to tangent point
    alpha = math.acos(dr / dx)  # in radians

    # Tangent points (upper tangent)
    P1u = C1 + np.array([r_big * math.sin(alpha),  r_big * math.cos(alpha)])
    P2u = C2 + np.array([r_small * math.sin(alpha), r_small * math.cos(alpha)])

    # Tangent points (lower tangent)
    P1l = C1 + np.array([r_big * math.sin(alpha),  -r_big * math.cos(alpha)])
    P2l = C2 + np.array([r_small * math.sin(alpha), -r_small * math.cos(alpha)])

    # Build a closed wire:
    # upper line: P1u -> P2u
    # arc on small circle: P2u -> P2l (right circle, around the outside)
    # lower line: P2l -> P1l
    # arc on big circle: P1l -> P1u (left circle, around the outside)
    #
    # Using tangent directions at points to define arc orientation robustly.
    def tangent_dir(center, point, ccw=True):
        v = point - center
        # rotate 90 deg for tangent
        if ccw:
            t = np.array([-v[1], v[0]])
        else:
            t = np.array([v[1], -v[0]])
        n = np.linalg.norm(t)
        return t / n if n > 0 else t

    # For the "outside" perimeter: on the right circle (small), traverse CCW from top to bottom along the right side
    # That corresponds to CCW direction at the top point going leftwards? We can set directions explicitly.
    # We'll use threePointArc with a midpoint on the desired side to avoid ambiguity.
    # Small circle arc (right side): midpoint at (C2.x + r_small, 0)
    mid_small_right = (C2 + np.array([r_small, 0.0])).tolist()
    # Big circle arc (left side): midpoint at (C1.x - r_big, 0)
    mid_big_left = (C1 + np.array([-r_big, 0.0])).tolist()

    w = (
        cq.Workplane("XY")
        .moveTo(P1u[0], P1u[1])
        .lineTo(P2u[0], P2u[1])
        .threePointArc(mid_small_right, (P2l[0], P2l[1]))
        .lineTo(P1l[0], P1l[1])
        .threePointArc(mid_big_left, (P1u[0], P1u[1]))
        .close()
    )

    final_result = w.extrude(extrude_w)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00037276/gpt_generated.stl")