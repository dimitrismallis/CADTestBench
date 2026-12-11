
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    cube_size = 40.0
    prism_size = cube_size / 4.0  # 10.0

    # --- Large Cube ---
    # Centered at origin, so it spans from -20 to +20 in X and Y, 0 to 40 in Z
    cube = cq.Workplane("XY").box(cube_size, cube_size, cube_size, centered=(True, True, False))

    # --- Right Triangular Prism ---
    # The prism will sit to the right of the cube (+X side), touching it.
    # The cube's right face is at x = +20.
    # We want two edges to align:
    #   - The prism's left vertical edge aligns with the cube's right-front vertical edge
    #     (at x = +20, y = -20, running along Z).
    #
    # The right triangle cross-section (in XY plane):
    #   - Right angle at the origin of the prism's local frame
    #   - Legs along +X and +Y directions
    #   - Vertices: (0, 0), (prism_size, 0), (0, prism_size)
    #
    # Place the prism so its left edge (at local x=0, y=0) sits at
    # the cube's right-front edge: world (x=+20, y=-20).
    # This means the prism extends from x=20 to x=30, y=-20 to y=-10.
    # The front-bottom edge of the cube (at x=20, y=-20) aligns with
    # the prism's left vertical edge.

    prism_origin_x = cube_size / 2.0        # +20
    prism_origin_y = -cube_size / 2.0       # -20

    prism = (
        cq.Workplane("XY")
        .workplane(offset=0)
        .moveTo(prism_origin_x, prism_origin_y)
        .lineTo(prism_origin_x + prism_size, prism_origin_y)
        .lineTo(prism_origin_x, prism_origin_y + prism_size)
        .close()
        .extrude(prism_size)
    )

    # --- Combine both shapes ---
    final_result = cube.union(prism)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00017291/gpt_generated.stl")