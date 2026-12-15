
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (given in "units"; CadQuery is unitless, typically mm) ---
    cyl_d = 0.375
    cyl_r = cyl_d / 2.0
    cyl_h = 0.691189

    # Slice definition:
    # A slanted cutting plane that intersects the top face along a chord of length L_top,
    # and reaches the opposite side at the base. This removes roughly ~1/3 of the cylinder.
    L_top = 0.208765

    # --- Base solid: cylinder on XY, base at Z=0 ---
    solid = cq.Workplane("XY").cylinder(cyl_h, cyl_r, centered=(True, True, False))

    # --- Build a large cutting wedge and subtract it ---
    # We construct a half-space-like solid by extruding a big triangle in the XZ plane
    # along Y, then rotate/position it so its cutting face matches the described slice.
    #
    # In the XZ plane (Y=0), define the cutting line by two points:
    #   P_top: on the top face at z=cyl_h, at x = x_top
    #   P_base: on the base at z=0, at x = -cyl_r (opposite side)
    #
    # Choose x_top so that the intersection chord on the top face has length L_top:
    # chord length c = 2*sqrt(r^2 - x^2)  =>  x = sqrt(r^2 - (c/2)^2)
    half_c = L_top / 2.0
    x_top = math.sqrt(max(cyl_r * cyl_r - half_c * half_c, 0.0))
    x_base = -cyl_r

    # Create a big triangular profile that represents the region to remove on the +X side
    # of the cutting line. We'll make it oversized so it fully covers the cylinder.
    margin = 5.0 * cyl_r + 5.0 * cyl_h
    x_far = cyl_r + margin
    z_far = cyl_h + margin

    # Triangle points in XZ (workplane "XZ" means 2D coords are (X, Z))
    # The cutting edge is between (x_top, cyl_h) and (x_base, 0).
    tri_pts = [
        (x_top, cyl_h),
        (x_base, 0.0),
        (x_far, -margin),   # far below to ensure full coverage
    ]

    cutter = (
        cq.Workplane("XZ")
        .polyline(tri_pts)
        .close()
        .extrude(2.0 * (cyl_r + margin), centered=True)  # extrude along Y
    )

    # Subtract cutter from cylinder
    sliced = solid.cut(cutter)

    # --- Orientation/positioning adjustments ---
    # Rotate so the slice is visually apparent and place base on Z=0 (already is),
    # then center in XY.
    final_result = (
        sliced
        .rotate((0, 0, 0), (0, 0, 1), 25)   # slight yaw for presentation
        .rotate((0, 0, 0), (1, 0, 0), 0)    # keep upright; adjust if needed
        .translate((0, 0, 0))
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00036518/gpt_generated.stl")