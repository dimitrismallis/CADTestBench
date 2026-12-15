
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions
    cube_size = 0.747683

    # "1/4th the size of the cube" interpreted as: right-triangle cross-section
    # that occupies 1/4 of the cube face area when placed in a cube corner.
    tri_leg = 0.498375  # base length and height (legs of the right triangle)
    prism_len = cube_size  # extrusion length equal to cube length

    # --- Shape 1: cube (centered on origin) ---
    cube = cq.Workplane("XY").box(cube_size, cube_size, cube_size, centered=True)

    # --- Shape 2: right triangular prism ---
    # Build prism by extruding a right triangle in the XY plane along +Z.
    # Triangle vertices: (0,0), (tri_leg,0), (0,tri_leg)
    prism_local = (
        cq.Workplane("XY")
        .polyline([(0, 0), (tri_leg, 0), (0, tri_leg)])
        .close()
        .extrude(prism_len)
    )

    # Position prism so that two of its edges align with cube edges:
    # - Put the triangle's right-angle corner at the cube's (-X,-Y) corner on the bottom face.
    # - Make prism bottom sit on cube bottom face (touching), with prism extending upward.
    #
    # Cube spans:
    #   X: [-cube_size/2, +cube_size/2]
    #   Y: [-cube_size/2, +cube_size/2]
    #   Z: [-cube_size/2, +cube_size/2]
    #
    # Prism (as built) spans:
    #   X: [0, tri_leg], Y: [0, tri_leg], Z: [0, prism_len]
    #
    # Translate so that:
    #   (0,0) -> (-cube_size/2, -cube_size/2)
    #   z=0   -> z=-cube_size/2  (touching at the bottom face)
    prism = prism_local.translate((-cube_size / 2.0, -cube_size / 2.0, -cube_size / 2.0))

    # Combine (touching/overlapping region depends on tri_leg vs cube_size, but they at least touch)
    final_result = cube.union(prism)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00017291/gpt_generated.stl")