
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Large cube: 40mm x 40mm x 40mm
    cube_size = 40.0

    # Small triangular prism: 1/4th the size → 10mm
    prism_size = cube_size / 4.0  # 10mm

    # Create the large cube centered at origin
    large_cube = (
        cq.Workplane("XY")
        .box(cube_size, cube_size, cube_size)
    )

    # The cube spans from -20 to +20 in X, Y, and Z.
    # We'll place the right triangular prism so that:
    #   - It sits on the same base plane (Z = -20)
    #   - Its left edge aligns with the right edge of the cube (X = +20)
    #   - Its back edge aligns with the back edge of the cube (Y = +20)
    #
    # The right triangular prism has a right-triangle cross-section:
    #   vertices at (0,0), (10,0), (0,10) in local XY
    # We position it so:
    #   - The right-angle corner is at (20, -20) in world XY
    #   - One leg goes along +X (away from cube) → to (30, -20)
    #   - Other leg goes along +Y (along cube face) → to (20, -10)
    # This aligns the prism's left edge (at X=20) with the cube's right face,
    # and the prism's bottom edge (at Y=-20) aligns with the cube's bottom edge.

    # Prism height (Z) = prism_size = 10mm
    # We want it to sit at the bottom of the cube: Z from -20 to -10

    # Build the triangular prism using a polygon extrusion
    # Triangle vertices in XY plane (local to workplane):
    # We'll work in world coordinates by offsetting the workplane

    # Place workplane at the bottom of where the prism will sit
    # Prism base Z = -20 (same as cube bottom)
    # Triangle in XY: (20, -20), (30, -20), (20, -10)

    prism = (
        cq.Workplane("XY")
        .workplane(offset=-cube_size / 2)  # Z = -20
        .polyline([
            (cube_size / 2,            -cube_size / 2),           # (20, -20)
            (cube_size / 2 + prism_size, -cube_size / 2),         # (30, -20)
            (cube_size / 2,            -cube_size / 2 + prism_size) # (20, -10)
        ])
        .close()
        .extrude(prism_size)  # extrude 10mm upward
    )

    # Combine both shapes
    result = large_cube.union(prism)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00017291/gpt_generated.stl")