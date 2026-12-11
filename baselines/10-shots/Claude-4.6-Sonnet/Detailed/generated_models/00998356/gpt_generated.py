
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Key dimensions
    base_length = 1.19143
    height = 0.85714
    extrude_h = 0.085714
    corner_r_inner = 0.094286
    corner_outer_d = 0.214604
    corner_r_outer = corner_outer_d / 2  # ~0.107302
    hole_d = 0.094286
    hole_r = hole_d / 2

    # Isosceles triangle vertices
    # Base centered on X axis, apex at top
    half_base = base_length / 2
    # Bottom left, bottom right, apex
    bl = (-half_base, 0)
    br = (half_base, 0)
    apex = (0, height)

    # The top corner is cut off with a flat edge near the top
    # We'll truncate the apex at some height below the apex
    # "positioned at a height of approximately 0.85714 units from the base"
    # This seems to mean the cut is at the apex height itself - let's interpret as
    # cutting a small amount from the top. We'll cut at height = height - small_cut
    # Since the prompt says "near the top" and the triangle height is 0.85714,
    # let's cut at y = height * 0.9 as a reasonable truncation
    cut_y = height * 0.88  # truncation height

    # Find x positions where the triangle sides intersect cut_y
    # Left side: from bl=(-half_base, 0) to apex=(0, height)
    # Parametric: x = -half_base + t*(half_base), y = t*height
    # t = cut_y / height
    t_cut = cut_y / height
    cut_x_left = -half_base + t_cut * half_base
    cut_x_right = half_base - t_cut * half_base

    # Build the truncated triangle profile using a wire/polygon
    # Points: bottom-left, bottom-right, top-right (truncated), top-left (truncated)
    # We'll use CadQuery to build this as a 2D sketch

    # For rounded bottom corners, we use fillets on the 2D sketch
    # Build the profile as a closed wire with rounded corners at bottom

    # Create the main truncated triangle shape
    pts = [
        (cut_x_left, cut_y),   # top-left of truncation
        (-half_base, 0),        # bottom-left
        (half_base, 0),         # bottom-right
        (cut_x_right, cut_y),  # top-right of truncation
    ]

    # Build 2D profile
    profile = (
        cq.Workplane("XY")
        .moveTo(pts[0][0], pts[0][1])
        .lineTo(pts[1][0], pts[1][1])
        .lineTo(pts[2][0], pts[2][1])
        .lineTo(pts[3][0], pts[3][1])
        .close()
    )

    # Extrude the profile
    solid = profile.extrude(extrude_h)

    # Fillet the bottom two vertical edges (corners)
    # The bottom corners are at (-half_base, 0) and (half_base, 0)
    # Fillet radius = corner_r_outer
    try:
        solid = solid.edges("|Z").fillet(corner_r_outer * 0.85)
    except:
        pass

    # Add small circular holes near each corner
    # Bottom-left hole
    bl_hole_x = -half_base + corner_r_outer * 1.2
    bl_hole_y = corner_r_outer * 1.2

    # Bottom-right hole
    br_hole_x = half_base - corner_r_outer * 1.2
    br_hole_y = corner_r_outer * 1.2

    # Top hole (near truncated top center)
    top_hole

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00998356/gpt_generated.stl")