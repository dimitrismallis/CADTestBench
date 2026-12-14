
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (units as provided)
    cyl_d = 0.02262
    cyl_r = cyl_d / 2.0
    cyl_h = 0.75

    hole_d = 0.015476
    hole_r = hole_d / 2.0

    # Offsets "from respective edges" along the cylinder height
    # (interpreted as distances from the top/bottom end faces)
    top_hole_from_top = 0.004167
    bottom_hole1_from_bottom = 0.123228
    bottom_hole2_from_bottom = 0.06399

    # Convert to Z positions in a Z-up cylinder spanning z=[0, cyl_h]
    z_top = cyl_h - top_hole_from_top
    z_bot1 = bottom_hole1_from_bottom
    z_bot2 = bottom_hole2_from_bottom

    # Radial placement: "hole near the bottom should be slightly closer to the cylinder's center"
    # Implement as two different radial offsets (both inside the cylinder radius).
    # (If you have exact radial offsets, replace these values.)
    r_offset_outer = cyl_r * 0.70
    r_offset_inner = cyl_r * 0.45  # slightly closer to center

    # Base cylinder
    base = cq.Workplane("XY").circle(cyl_r).extrude(cyl_h)

    # Create 3 radial holes (modeled as cylinders whose axes are along X, cut through the part)
    # Use generous length so they fully cut through the cylinder.
    cut_len = cyl_d * 6.0

    def radial_hole_at(z, y_off):
        # A cylinder along X, centered at (0, y_off, z)
        return (
            cq.Workplane("YZ")
            .center(y_off, z)
            .circle(hole_r)
            .extrude(cut_len, both=True)
        )

    holes = (
        radial_hole_at(z_top,  r_offset_outer)   # near top
        .union(radial_hole_at(z_bot1, r_offset_outer))  # near bottom (outer)
        .union(radial_hole_at(z_bot2, r_offset_inner))  # near bottom (closer to center)
    )

    result = base.cut(holes)

    # Rotate and translate for "proper orientation"
    # (Rotate so the original Z axis maps to X; then translate to center around origin in Z)
    result = (
        result
        .rotate((0, 0, 0), (0, 1, 0), 90)   # rotate 90° about Y
        .translate((0, 0, -cyl_h / 2.0))    # move so mid-length is near origin
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00521230/gpt_generated.stl")