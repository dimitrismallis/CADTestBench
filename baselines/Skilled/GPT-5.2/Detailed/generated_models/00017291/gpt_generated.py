
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    cube_size = 0.747683

    tri_base = 0.498375   # right triangle base length (X direction)
    tri_height = 0.498375 # right triangle height (Z direction)
    tri_extrude = cube_size  # extrusion length (Y direction)

    # --- Shape 1: Cube (centered on origin) ---
    cube = cq.Workplane("XY").box(cube_size, cube_size, cube_size, centered=True)

    # Cube extents (since centered=True)
    x_min = -cube_size / 2.0
    y_min = -cube_size / 2.0
    z_min = -cube_size / 2.0

    # --- Shape 2: Right triangular prism ---
    # Build triangle in XZ plane with right angle at (0,0) in that plane:
    # Points: (0,0), (tri_base,0), (0,tri_height)
    # Then extrude along +Y by tri_extrude.
    prism_local = (
        cq.Workplane("XZ")
        .polyline([(0, 0), (tri_base, 0), (0, tri_height)])
        .close()
        .extrude(tri_extrude)
    )

    # Position prism so that two of its edges align with cube edges:
    # - Align prism's Y-min face to cube's Y-min face  -> translate in Y by y_min
    # - Align prism's right-angle vertex to cube's (x_min, z_min) corner -> translate in X,Z
    prism = prism_local.translate((x_min, y_min, z_min))

    # Combine into one returned Workplane (touching, not intersecting beyond shared faces/edges)
    final_result = cube.union(prism)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00017291/gpt_generated.stl")