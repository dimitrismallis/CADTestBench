
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    cube_size = 0.747683
    
    # The triangular prism dimensions
    # "1/4th the size of the cube" - base length and height of 0.498375
    tri_base = 0.498375
    tri_height = 0.498375
    extrusion_length = cube_size  # extrusion length equals cube's length
    
    # Create the large cube centered at origin
    cube = cq.Workplane("XY").box(cube_size, cube_size, cube_size)
    
    # The cube spans from -cube_size/2 to +cube_size/2 in X and Y
    # and from -cube_size/2 to +cube_size/2 in Z
    half = cube_size / 2.0
    
    # Create the right triangular prism
    # The right triangle has legs of tri_base and tri_height
    # We want two edges of the prism to align with edges of the cube
    # Position the triangle so it sits against the right face (x = +half) of the cube
    # and bottom face (z = -half) of the cube
    
    # The triangle vertices in the XZ plane:
    # - Corner at (half, -half): aligns with cube edge
    # - Corner at (half + tri_base, -half): extends outward in X
    # - Corner at (half, -half + tri_height): aligns with cube edge going up
    # This way two edges of the prism align with the cube's right face edges
    
    # Build the prism by extruding along Y axis
    # The prism should span the same Y range as the cube: -half to +half
    
    # Create triangle in XZ plane, extrude along Y
    # Use XZ workplane
    prism = (
        cq.Workplane("XZ")
        .moveTo(half, -half)
        .lineTo(half + tri_base, -half)
        .lineTo(half, -half + tri_height)
        .close()
        .extrude(extrusion_length)
    )
    
    # The extrude goes in +Y direction from Y=0
    # We need to center it: move it by -extrusion_length/2 in Y
    prism = prism.translate((0, -extrusion_length / 2.0, 0))
    
    # Combine both shapes
    result = cube.union(prism)
    
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00017291/gpt_generated.stl")