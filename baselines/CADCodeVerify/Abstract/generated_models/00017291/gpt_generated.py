import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    cube_size = 40
    prism_size = cube_size / 2  # 1/4 volume, so side = 1/2

    # Create the large cube centered at origin
    cube = cq.Workplane("XY").box(cube_size, cube_size, cube_size, centered=True)

    # Create the right triangular prism as a separate object
    # The right triangle will be in the XY plane, with legs along X and Y
    # Place the right angle at (0,0), legs along +X and +Y, extrude along Z
    prism = (
        cq.Workplane("XY")
        .moveTo(0, 0)
        .lineTo(prism_size, 0)
        .lineTo(0, prism_size)
        .close()
        .extrude(prism_size)
    )

    # Position the prism so it touches the cube, not as a cut
    # Align the prism's bottom edge (from (0,0,0) to (prism_size,0,0)) with the cube's -X, -Y, -Z to (-X+prism_size, -Y, -Z) edge
    # The cube is centered at (0,0,0), so its -X, -Y, -Z corner is at (-cube_size/2, -cube_size/2, -cube_size/2)
    # Move the prism so its bottom face is flush with the cube's -Z face, and its right angle corner is at the -X, -Y, -Z corner
    # To make the prism clearly visible and touching, shift it slightly along -Y so it is outside the cube, but still touching and aligned
    prism = prism.translate((
        -cube_size/2,                # align X edge
        -cube_size/2 - prism_size,   # move to -Y face of cube, so it's outside and touching
        -cube_size/2                 # align Z edge
    ))

    # Combine both shapes as a union (not a cut)
    result = cube.union(prism)
    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00017291/gpt_generated.stl')