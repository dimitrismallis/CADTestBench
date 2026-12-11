
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    base_len = 1.19143
    tri_h = 0.85714
    thickness = 0.085714

    # Bottom corner rounding: interpret as a fillet radius (outer diameter given)
    inner_r = 0.094286
    outer_d = 0.214604
    corner_r = outer_d / 2.0  # use outer radius for visible rounding

    # Small corner holes
    corner_hole_d = 0.094286
    corner_hole_r = corner_hole_d / 2.0

    # Top cut (flat edge near top)
    top_flat_y = tri_h * 0.92  # "near the top"; prompt gives height ~0.85714, so keep close
    # Rectangular notch cut from the top flat edge
    notch_w = base_len * 0.22
    notch_h = tri_h * 0.10

    # Cylindrical hole near base center
    base_hole_d = corner_hole_d * 1.2
    base_hole_r = base_hole_d / 2.0

    # --- 2D profile: isosceles triangle, then truncate top with a line ---
    # Place base on Y=0, centered on X=0. Apex at (0, tri_h).
    p_left = (-base_len / 2.0, 0.0)
    p_right = ( base_len / 2.0, 0.0)
    p_apex = (0.0, tri_h)

    # Intersections of horizontal truncation line y=top_flat_y with the two sides
    # Left side from p_left to p_apex, right side from p_right to p_apex
    def lerp(p0, p1, t):
        return (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t)

    tL = (top_flat_y - p_left[1]) / (p_apex[1] - p_left[1])
    tR = (top_flat_y - p_right[1]) / (p_apex[1] - p_right[1])
    p_top_left = lerp(p_left, p_apex, tL)
    p_top_right = lerp(p_right, p_apex, tR)

    # Build truncated triangle wire
    profile = (
        cq.Workplane("XY")
        .moveTo(*p_left)
        .lineTo(*p_right)
        .lineTo(*p_top_right)
        .lineTo(*p_top_left)
        .close()
    )

    # Extrude to 3D
    solid = profile.extrude(thickness)

    # Fillet the two bottom corners (edges that meet at the bottom vertices)
    # Select vertical edges near the bottom corners by nearest-to-point selection.
    # Use a small Z offset to ensure we hit the vertical edges.
    z_mid = thickness / 2.0
    solid = (
        solid
        .edges(cq.selectors.NearestToPointSelector((p_left[0], p_left[1], z_mid))).fillet(corner_r)
        .edges(cq.selectors.NearestToPointSelector((p_right[0], p_right[1], z_mid))).fillet(corner_r)
    )

    # --- Corner holes near each corner (3 holes) ---
    # Place holes slightly inset from each corner along angle bisectors (simple heuristic).
    inset = max(corner_r, corner_hole_r) * 1.25

    # Compute approximate inset points:
    # Bottom corners inset towards center and upward a bit
    hole_left = (p_left[0] + inset, p_left[1] + inset * 0.6)
    hole_right = (p_right[0] - inset, p_right[1] + inset * 0.6)
    # Top corner hole: inset downward from the truncated top edge center
    top_center = ((p_top_left[0] + p_top_right[0]) / 2.0, top_flat_y)
    hole_top = (top_center[0], top_center[1] - inset * 0.8)

    solid = (
        solid
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .pushPoints([hole_left, hole_right, hole_top])
        .hole(corner_hole_d)
    )

    # --- Rectangular cut from the top flat edge (notch) ---
    # Cut a rectangle centered on the top flat edge, cutting down through the part.
    solid = (
        solid
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .center(top_center[0], top_center[1])
        .rect(notch_w, notch_h)
        .cutThruAll()
    )

    # --- Cylindrical hole near base center ---
    base_center = (0.0, inset * 0.55)
    solid = (
        solid
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .center(base_center[0], base_center[1])
        .hole(base_hole_d)
    )

    # --- Rotate and translate final object (generic alignment) ---
    # Rotate 90 deg about X so thickness goes along Y, then translate to put base on Z=0.
    final_result = (
        solid
        .rotate((0, 0, 0), (1, 0, 0), 90)
        .translate((0, 0, thickness / 2.0))
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00998356/gpt_generated.stl")