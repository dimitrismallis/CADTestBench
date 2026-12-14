
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as provided) ---
    base_len = 1.19143
    tri_h = 0.85714
    thickness = 0.085714

    # Bottom corner rounding:
    r_inner = 0.094286                 # "inner circle" radius (also used for hole diameter below per prompt)
    outer_d = 0.214604                 # outer diameter for rounding
    r_outer = outer_d / 2.0

    # Corner hole diameter (per prompt)
    hole_d = 0.094286

    # Top corner cutoff (flat edge near top)
    # Place a horizontal cut a bit below the apex to create a flat edge.
    # Prompt says "positioned at a height of approximately 0.85714 units from the base"
    # which is the apex height; to actually create a flat edge we offset slightly downward.
    top_flat_y = tri_h - 0.10 * tri_h  # ~10% below apex

    # Rectangular section cut from the top flat edge
    top_notch_w = 0.28 * base_len
    top_notch_h = 0.10 * tri_h

    # Cylindrical hole near base center
    base_hole_d = 0.14 * base_len
    base_hole_y = 0.12 * tri_h  # slightly above base

    # --- Construct 2D profile on XY ---
    # Isosceles triangle with base centered on X axis, base on Y=0
    A = (-base_len / 2.0, 0.0)     # left base
    B = ( base_len / 2.0, 0.0)     # right base
    C = (0.0, tri_h)               # top

    # Main triangle face
    wp = cq.Workplane("XY").polyline([A, B, C]).close()

    # Round the two bottom corners:
    # Use a fillet radius constrained by geometry; pick r_outer as requested
    # and clamp to avoid failures if too large.
    max_fillet = min(base_len * 0.2, tri_h * 0.2)
    fillet_r = min(r_outer, max_fillet)
    wp = wp.vertices().fillet(fillet_r)

    # Cut off top corner with a straight line to create a flat edge:
    # Perform a "chop" using a large rectangle that removes everything above y=top_flat_y.
    chop = (
        cq.Workplane("XY")
        .center(0, top_flat_y + tri_h)
        .rect(4 * base_len, 4 * tri_h)
        .extrude(thickness)
    )

    # Extrude the (still-2D) profile to 3D first for robust boolean ops
    solid = wp.extrude(thickness)

    # Remove apex region to create top flat
    solid = solid.cut(chop)

    # Corner holes (near each corner of the triangle).
    # Place them inset from the corners a bit so they remain inside after fillets/cut.
    inset = 0.14 * base_len
    # Left base hole
    p1 = (A[0] + inset, A[1] + inset * 0.6)
    # Right base hole
    p2 = (B[0] - inset, B[1] + inset * 0.6)
    # Near top (below the flat edge)
    p3 = (0.0, top_flat_y - 0.12 * tri_h)

    solid = (
        solid.faces(">Z").workplane()
        .pushPoints([p1, p2, p3])
        .hole(hole_d)
    )

    # Rectangular section cut from the top flat edge (a notch taken from the top)
    # Cut a rectangle that intersects the top edge region.
    top_cut = (
        cq.Workplane("XY")
        .center(0, top_flat_y - top_notch_h * 0.5)
        .rect(top_notch_w, top_notch_h)
        .extrude(thickness)
    )
    solid = solid.cut(top_cut)

    # Cylindrical hole near base center (through-hole)
    solid = (
        solid.faces(">Z").workplane()
        .center(0, base_hole_y)
        .hole(base_hole_d)
    )

    # --- Rotate and translate to align/position as required ---
    # (No explicit target coordinate system given; apply a reasonable example transform.)
    # Rotate about X to stand slightly, then translate so base sits near Z=0.
    solid = solid.rotate((0, 0, 0), (1, 0, 0), 0)  # keep flat by default
    solid = solid.translate((0.0, 0.0, thickness / 2.0))  # move so bottom is at Z=0

    final_result = solid
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00998356/gpt_generated.stl")