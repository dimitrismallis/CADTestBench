
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    cube_size = 0.747683
    # Prism base dimensions: 1/4 the area of cube face => half the linear dimensions
    # base_length and height of right triangle = cube_size * (1/2) ≈ 0.373841
    # But prompt says base length and height = 0.498375 (which is cube_size * 2/3 approx)
    # Use the given value directly
    tri_base = 0.498375
    tri_height = 0.498375
    extrusion_length = cube_size  # extrusion along the cube's length

    # --- Large Cube ---
    # Centered at origin, so it spans from -cube_size/2 to +cube_size/2 in X, Y, Z
    cube = cq.Workplane("XY").box(cube_size, cube_size, cube_size)

    # --- Right Triangular Prism ---
    # The right triangle has legs of length tri_base and tri_height.
    # We want two edges of the prism to align with edges of the cube.
    # 
    # The cube's top-right edge (at x = +cube_size/2, z = +cube_size/2) runs along Y.
    # We'll place the triangular prism so that:
    #   - One vertical edge aligns with the cube's right face (x = +cube_size/2)
    #   - One horizontal edge aligns with the cube's top face (z = +cube_size/2)
    #   - The prism extends outward from the cube in the +X direction
    #
    # The right triangle vertices (in XZ plane):
    #   A = (cube_size/2, cube_size/2)          <- corner touching cube top-right edge
    #   B = (cube_size/2 + tri_base, cube_size/2) <- extends right along top
    #   C = (cube_size/2, cube_size/2 - tri_height) <- extends down along right face
    #
    # Extrude along Y axis (the cube's length direction)
    # The cube spans Y from -cube_size/2 to +cube_size/2
    # So we extrude from y = -cube_size/2 to y = +cube_size/2

    half = cube_size / 2.0

    # Build the triangular profile in the XZ plane
    # We'll use the XZ workplane and draw the triangle, then extrude along Y
    # In CadQuery XZ workplane: x->X, y->Z (the "up" in XZ is Z)
    # 
    # Triangle vertices in XZ plane:
    #   A = (half, half)
    #   B = (half + tri_base, half)
    #   C = (half, half - tri_height)
    #
    # Extrude along the normal of XZ plane which is Y, for cube_size length
    # centered on Y=0 (same as cube)

    prism = (
        cq.Workplane("XZ")
        .moveTo(half, half)
        .lineTo(half + tri_base, half)
        .lineTo(half, half - tri_height)
        .close()
        .extrude(cube_size)  # extrudes along Y, centered at Y=0
    )

    # --- Combine both shapes ---
    final_result = cube.union(prism)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00017291/gpt_generated.stl")