
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    # Parameters (mm)
    r_big = 25.0
    r_small = 12.0
    center_dist = 2.0 * r_big  # approximately equal to diameter of larger circle
    thickness = 8.0

    # Circle centers on X axis
    c1 = np.array([0.0, 0.0])              # big circle center
    c2 = np.array([center_dist, 0.0])      # small circle center

    # Compute external tangent points for two circles (open-belt / taut chain profile)
    # Using standard construction:
    # Let d = |c2-c1|, dr = r_big - r_small
    # alpha = acos(dr/d)
    # theta = atan2(dy, dx) (here 0)
    # Tangent points are at angles +/- alpha from the centerline, with matching normals.
    d = float(np.linalg.norm(c2 - c1))
    if d <= abs(r_big - r_small):
        raise ValueError("Circle separation must be greater than |r_big - r_small| for external tangents.")

    theta = math.atan2(c2[1] - c1[1], c2[0] - c1[0])  # 0 in this setup
    alpha = math.acos((r_big - r_small) / d)

    # Two tangency angles (upper and lower)
    ang1_u = theta + alpha
    ang1_l = theta - alpha

    # For external tangents, the small-circle tangency points use the same normal direction
    # (i.e., same angle from its center).
    ang2_u = theta + alpha
    ang2_l = theta - alpha

    # Tangency points
    p1_u = c1 + r_big * np.array([math.cos(ang1_u), math.sin(ang1_u)])
    p1_l = c1 + r_big * np.array([math.cos(ang1_l), math.sin(ang1_l)])
    p2_u = c2 + r_small * np.array([math.cos(ang2_u), math.sin(ang2_u)])
    p2_l = c2 + r_small * np.array([math.cos(ang2_l), math.sin(ang2_l)])

    # Build a closed wire:
    # upper tangent line -> arc on small circle (upper to lower) -> lower tangent line ->
    # arc on big circle (lower to upper)
    # Use three-point arcs to ensure the correct side of each circle is used.
    # Small circle arc should go around the "right" side (bulging outward), so use a mid-point at +X from c2.
    # Big circle arc should go around the "left" side, so use a mid-point at -X from c1.
    mid_small = (c2 + np.array([r_small, 0.0])).tolist()
    mid_big = (c1 + np.array([-r_big, 0.0])).tolist()

    wire = (
        cq.Workplane("XY")
        .moveTo(float(p1_u[0]), float(p1_u[1]))
        .lineTo(float(p2_u[0]), float(p2_u[1]))  # upper tangent
        .threePointArc(mid_small, (float(p2_l[0]), float(p2_l[1])))  # small circle outer arc
        .lineTo(float(p1_l[0]), float(p1_l[1]))  # lower tangent
        .threePointArc(mid_big, (float(p1_u[0]), float(p1_u[1])))    # big circle outer arc
        .close()
    )

    final_result = wire.extrude(thickness)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00037276/gpt_generated.stl")