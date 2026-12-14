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
        # --- Parameters ---
        cube_size = 40.0               # large cube edge length
        prism_scale = 0.25             # 1/4th the size (linear scale)
        prism_len = cube_size * prism_scale  # prism extrusion length (along X)
        tri_leg = cube_size * prism_scale    # right triangle legs (in Y and Z)
    
        # --- Shape 1: Cube ---
        cube = cq.Workplane("XY").box(cube_size, cube_size, cube_size, centered=True)
    
        # --- Shape 2: Right triangular prism ---
        # Build the triangular cross-section on the YZ plane, then extrude along +X.
        # Triangle vertices in (Y,Z): (0,0), (-tri_leg,0), (0,-tri_leg)
        # This puts the right angle at the origin, with legs along -Y and -Z.
        prism_local = (
            cq.Workplane("YZ")
            .polyline([(0, 0), (-tri_leg, 0), (0, -tri_leg)])
            .close()
            .extrude(prism_len)  # along +X normal of YZ plane
        )
    
        # Place prism so it touches the cube at cube's +X face (x = +cube_size/2)
        # and align two edges:
        # - prism edge along Y at Z=0 aligns with cube's top-front edge on +X face
        # - prism edge along Z at Y=0 aligns with cube's top-right edge on +X face
        #
        # In the prism's local coordinates:
        # - The rectangular face at x=0 lies in the YZ plane.
        # - Its right-angle corner is at (x=0, y=0, z=0).
        #
        # We map that corner to the cube's +X face top-front corner:
        # cube corner: x=+cube/2, y=+cube/2, z=+cube/2
        prism = prism_local.translate((cube_size / 2.0, cube_size / 2.0, cube_size / 2.0))
    
        # Return as a single touching assembly (fused into one solid)
        result = cube.union(prism)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00017291/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00017291/gpt_generated.step')
