
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    large_diameter = 0.485133
    small_diameter = 0.157385
    total_length = 0.993343
    extrude_width = 0.243343

    large_radius = large_diameter / 2.0
    small_radius = small_diameter / 2.0

    # Distance between centers = total_length - large_radius - small_radius
    center_distance = total_length - large_radius - small_radius

    # Centers of the two circles
    # Place large circle center at origin, small circle center to the right
    cx_large = 0.0
    cy_large = 0.0
    cx_small = center_distance
    cy_small = 0.0

    # --- Compute tangent lines between the two circles (external tangents) ---
    # For two circles with radii r1, r2 and centers C1, C2,
    # external tangent lines touch both circles on the same side.
    # The tangent offset angle: sin(alpha) = (r1 - r2) / d
    # where d = distance between centers
    d = center_distance
    r1 = large_radius
    r2 = small_radius

    # External tangent: sin(alpha) = (r1 - r2) / d
    sin_alpha = (r1 - r2) / d
    cos_alpha = math.sqrt(1.0 - sin_alpha ** 2)
    alpha = math.asin(sin_alpha)

    # Direction from large center to small center
    dx = cx_small - cx_large
    dy = cy_small - cy_large
    angle_centers = math.atan2(dy, dx)  # = 0 since both on x-axis

    # For external tangents:
    # Tangent point on circle 1 (large): offset perpendicular by r1
    # Tangent point on circle 2 (small): offset perpendicular by r2
    # Upper tangent: perpendicular direction rotated by (pi/2 - alpha) from center line
    # Lower tangent: perpendicular direction rotated by -(pi/2 - alpha)

    # Upper tangent points
    angle_upper = angle_centers + math.pi / 2.0 - alpha
    # Wait, let me use the standard formula:
    # The tangent line direction makes angle (angle_centers + alpha) with x-axis
    # Perpendicular to tangent is at angle (angle_centers + alpha + pi/2)

    # Tangent direction angle for upper tangent
    tang_angle_upper = angle_centers + alpha  # angle of tangent line direction
    perp_upper = tang_angle_upper + math.pi / 2.0  # perpendicular (outward normal)

    # Tangent points on large circle (upper)
    t1_upper_x = cx_large + r1 * math.cos(perp_upper)
    t1_upper_y = cy_large + r1 * math.sin(perp_upper)

    # Tangent points on small circle (upper)
    t2_upper_x = cx_small + r2 * math.cos(perp_upper)
    t2_upper_y = cy_small + r2 * math.sin(perp_upper)

    # Lower tangent (mirror of upper)
    tang_angle_lower = angle_centers - alpha
    perp_lower = tang_angle_lower - math.pi / 2.0

    t1_lower_x = cx_large + r1 * math.cos(perp_lower)
    t1_lower_y = cy_large + r1 * math.sin(perp_lower)

    t2_lower_x = cx_small + r2 * math.cos(perp_lower)
    t2_lower_y = cy_small + r2 * math.sin(perp_lower)

    # --- Build the closed profile using edges ---
    # The profile consists of:
    # 1. Arc on large circle from lower tangent

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00037276/gpt_generated.stl")