
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters
    cube_size = 40.0  # large cube edge length
    prism_scale = 0.25
    prism_len = cube_size * prism_scale  # prism length in X
    prism_w = cube_size * prism_scale    # prism width in Y
    prism_h = cube_size * prism_scale    # prism height in Z

    # --- Shape 1: Large cube (centered at origin) ---
    cube = cq.Workplane("XY").box(cube_size, cube_size, cube_size, centered=True)

    # --- Shape 2: Right triangular prism (1/4 size of cube) ---
    # Build a right triangle in the YZ plane with legs prism_w (along +Y) and prism_h (along +Z),
    # then extrude along +X by prism_len.
    tri_prism = (
        cq.Workplane("YZ")
        .polyline([(0, 0), (prism_w, 0), (0, prism_h)])
        .close()
        .extrude(prism_len)
    )

    # Position the prism so it touches the cube and aligns two edges:
    # - Make the prism's X-min face coincide with the cube's X-max face (touching).
    # - Make the prism's Y=0 and Z=0 edges coincide with the cube's Y-max and Z-max edges (two edges aligned).
    #
    # Cube X-max = +cube_size/2
    # Prism X-min = 0 (as extruded from YZ plane)
    # Cube Y-max = +cube_size/2, Cube Z-max = +cube_size/2
    # Prism has edges at Y=0 and Z=0 in its local coordinates.
    tri_prism = tri_prism.translate((cube_size / 2.0, cube_size / 2.0, cube_size / 2.0))

    # Combine (touching, not intersecting)
    final_result = cube.union(tri_prism)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00017291/gpt_generated.stl")