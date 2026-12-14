
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    d_big = 0.485133
    d_small = 0.157385
    r_big = d_big / 2.0
    r_small = d_small / 2.0

    total_len = 0.993343
    # Center-to-center separation per prompt:
    # "difference between the total length and the sum of the radii"
    center_dist = total_len - (r_big + r_small)

    extrude_w = 0.243343

    # Place circle centers on X axis
    c1 = np.array([0.0, 0.0])              # big circle center
    c2 = np.array([center_dist, 0.0])      # small circle center

    # --- Compute external tangent points for two circles (same-side tangents) ---
    # For circles with centers separated by d, radii r1, r2:
    # Let theta = acos((r1 - r2)/d). Tangent points are:
    # P1 = C1 + r1 * [cos(theta),  sin(theta)]
    # P2 = C2 + r2 * [cos(theta),  sin(theta)]
    # and mirrored for the lower tangent with -sin(theta).
    d = float(np.linalg.norm(c2 - c1))
    if d <= abs(r_big - r_small):
        raise ValueError("Circle separation too small to form external tangents.")

    theta = math.acos((r_big - r_small) / d)
    ct, st = math.cos(theta), math.sin(theta)

    p1_top = (c1 + r_big * np.array([ct,  st])).tolist()
    p2_top = (c2 + r_small * np.array([ct,  st])).tolist()
    p1_bot = (c1 + r_big * np.array([ct, -st])).tolist()
    p2_bot = (c2 + r_small * np.array([ct, -st])).tolist()

    # --- Build closed 2D profile: arc on big -> top tangent -> arc on small -> bottom tangent ---
    # Use 3-point arcs with a mid-point on each circle to ensure correct curvature.
    # Big circle: from bottom tangent point to top tangent point (left-side arc)
    mid_big = (c1 + r_big * np.array([-1.0, 0.0])).tolist()

    # Small circle: from top tangent point to bottom tangent point (right-side arc)
    mid_small = (c2 + r_small * np.array([1.0, 0.0])).tolist()

    profile = (
        cq.Workplane("XY")
        .moveTo(p1_bot[0], p1_bot[1])
        .threePointArc(mid_big, (p1_top[0], p1_top[1]))     # big circle arc
        .lineTo(p2_top[0], p2_top[1])                       # top tangent line
        .threePointArc(mid_small, (p2_bot[0], p2_bot[1]))   # small circle arc
        .lineTo(p1_bot[0], p1_bot[1])                       # bottom tangent line
        .close()
    )

    final_result = profile.extrude(extrude_w)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00037276/gpt_generated.stl")