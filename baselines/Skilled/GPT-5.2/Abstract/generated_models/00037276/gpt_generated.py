
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    r_big = 25.0
    r_small = 12.0
    center_dist = 2.0 * r_big  # approximately the diameter of the larger circle
    thickness = 8.0            # extrusion height

    # Circle centers along X axis
    c1 = (0.0, 0.0)                 # big circle center
    c2 = (center_dist, 0.0)         # small circle center

    # --- Compute external tangent points for two circles (same-side tangents) ---
    # For circles with radii r1, r2 and center distance d:
    # angle offset alpha = acos((r1 - r2)/d)
    # tangent points are at angles +/- alpha from the centerline.
    r1, r2 = r_big, r_small
    d = center_dist
    if d <= abs(r1 - r2):
        raise ValueError("Center distance must be greater than |r_big - r_small| for external tangents.")

    alpha = math.acos((r1 - r2) / d)

    # Big circle tangent points
    p1_top = (c1[0] + r1 * math.cos(alpha),  c1[1] + r1 * math.sin(alpha))
    p1_bot = (c1[0] + r1 * math.cos(alpha),  c1[1] - r1 * math.sin(alpha))

    # Small circle tangent points (same-side external tangents)
    p2_top = (c2[0] + r2 * math.cos(alpha),  c2[1] + r2 * math.sin(alpha))
    p2_bot = (c2[0] + r2 * math.cos(alpha),  c2[1] - r2 * math.sin(alpha))

    # --- Build a single closed wire: arc on big -> top line -> arc on small -> bottom line ---
    # Use 3-point arcs to avoid needing explicit start/end angle parameters.
    # For the "outer" arcs, the midpoint is chosen on the left side of each circle.
    big_mid_left = (c1[0] - r1, c1[1])
    small_mid_left = (c2[0] - r2, c2[1])

    chain_profile = (
        cq.Workplane("XY")
        .moveTo(*p1_top)
        # Big circle outer arc from top tangent to bottom tangent (via leftmost point)
        .threePointArc(big_mid_left, p1_bot)
        # Bottom straight run (tangent line) from big to small
        .lineTo(*p2_bot)
        # Small circle outer arc from bottom tangent to top tangent (via leftmost point)
        .threePointArc(small_mid_left, p2_top)
        # Top straight run back to start
        .lineTo(*p1_top)
        .close()
    )

    final_result = chain_profile.extrude(thickness)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00037276/gpt_generated.stl")