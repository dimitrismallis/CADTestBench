
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    cyl_d = 0.02262
    cyl_r = cyl_d / 2.0
    cyl_h = 0.75

    hole_d = 0.015476
    hole_r = hole_d / 2.0

    # Offsets "from respective edges" interpreted as:
    # - radial offsets from the cylinder side surface (edge) toward the center
    # - axial offsets from the top/bottom end faces
    #
    # Given values:
    # 0.004167  -> radial inset from side surface for the "slightly closer to center" bottom hole
    # 0.123228  -> axial offset down from the top face for the top hole
    # 0.06399   -> axial offset up from the bottom face for the bottom holes
    radial_inset_closer = 0.004167
    top_axial_offset = 0.123228
    bottom_axial_offset = 0.06399

    # Derived placement radii (distance from cylinder centerline in XY)
    # "near the bottom should be slightly closer to the cylinder's center"
    # -> one bottom hole uses the inset; the other bottom hole is placed nearer the side (no inset).
    r_bottom_closer = max(0.0, cyl_r - radial_inset_closer)
    r_bottom_outer = max(0.0, cyl_r - 1e-6)  # essentially at the side surface (kept inside by epsilon)

    # Axial Z positions (cylinder centered at Z=0)
    z_top = (cyl_h / 2.0) - top_axial_offset
    z_bottom = -(cyl_h / 2.0) + bottom_axial_offset

    # --- Base cylinder (long and thin) ---
    base = cq.Workplane("XY").cylinder(cyl_h, cyl_r)

    # --- Create 3 cross-holes (axes along X) ---
    # Use cut with cylinders oriented along X, positioned at given Z and radial offsets in Y.
    # One near top, two near bottom (one slightly closer to center).
    hole_len = cyl_d * 3.0  # long enough to cut through

    top_hole = (
        cq.Workplane("YZ")
        .center(0, z_top)          # (Y, Z) on YZ plane
        .circle(hole_r)
        .extrude(hole_len, both=True)
    )

    bottom_hole_outer = (
        cq.Workplane("YZ")
        .center(r_bottom_outer, z_bottom)  # offset in +Y
        .circle(hole_r)
        .extrude(hole_len, both=True)
    )

    bottom_hole_closer = (
        cq.Workplane("YZ")
        .center(-r_bottom_closer, z_bottom)  # offset in -Y, slightly closer to center
        .circle(hole_r)
        .extrude(hole_len, both=True)
    )

    part = base.cut(top_hole).cut(bottom_hole_outer).cut(bottom_hole_closer)

    # --- Rotate and translate for "proper orientation" ---
    # Default cylinder axis is Z. Rotate so axis becomes X, then translate so the minimum corner is near origin.
    part = part.rotate((0, 0, 0), (0, 1, 0), 90)

    # Translate so the solid is in +X (roughly) and centered in YZ
    # (simple, deterministic shift)
    part = part.translate((cyl_h / 2.0, 0, 0))

    final_result = part
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00521230/gpt_generated.stl")