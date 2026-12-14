import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        cube_len = 0.747683
    
        tri_leg = 0.498375
        prism_len = cube_len  # extrusion length
    
        # Cube centered at origin
        cube = cq.Workplane("XY").box(cube_len, cube_len, cube_len, centered=True)
    
        # Triangular prism:
        # Right triangle in XY with right angle at (0,0), legs along +X and +Y.
        # Extrude along +Z by prism_len.
        prism = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(tri_leg, 0)
            .lineTo(0, tri_leg)
            .close()
            .extrude(prism_len)  # z: 0 -> prism_len
        )
    
        # Position prism so that two triangle-leg edges align with cube edges.
        # Choose cube corner at (+X/2, +Y/2, -Z/2) (bottom, +X,+Y corner).
        # Put triangle right-angle vertex at that corner in XY, and align bottom faces (z=0) to cube bottom (z=-cube_len/2).
        corner_x = cube_len / 2
        corner_y = cube_len / 2
        cube_bottom_z = -cube_len / 2
    
        # Additionally, to avoid overlap with cube, place triangle in the +X,+Y outside quadrant relative to that corner.
        # Since the triangle legs go in +X and +Y from the vertex, and the cube from that corner extends in -X and -Y,
        # there will be no intersection—only alignment along the two edges that emanate from the corner.
        prism = prism.translate((corner_x, corner_y, cube_bottom_z))
    
        # Return both solids (touching/aligned)
        return cq.Workplane("XY").add(cube).add(prism)
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00017291/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00017291/gpt_generated.step')
