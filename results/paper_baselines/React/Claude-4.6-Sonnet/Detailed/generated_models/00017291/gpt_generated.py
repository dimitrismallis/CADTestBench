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
        # Cube dimensions
        L = 0.747683
    
        # Triangular prism dimensions
        tri_leg = 0.498375  # base length and height of right triangle
        tri_extrusion = L   # extrusion length equals cube's length
    
        # Create the cube centered at origin
        cube = cq.Workplane("XY").box(L, L, L)
    
        # Create the right triangular prism
        # Right triangle with legs tri_leg in X and Y directions
        # The prism is extruded along Z axis (length = L)
        # 
        # Position: place the prism so two of its edges align with edges of the cube
        # The cube's right face is at x = L/2
        # The cube's front face is at y = L/2
        # 
        # We'll place the prism adjacent to the right face of the cube
        # The right triangle vertices (in XY plane):
        #   - Corner at (L/2, -L/2) - aligns with cube's right-front-bottom edge
        #   - Corner at (L/2 + tri_leg, -L/2) - extends in +X
        #   - Corner at (L/2, -L/2 + tri_leg) - extends in +Y
        # 
        # Two edges of the prism align with edges of the cube:
        # Edge 1: from (L/2, -L/2) to (L/2, -L/2 + tri_leg) - lies on cube's right face plane
        # Edge 2: from (L/2, -L/2) to (L/2 + tri_leg, -L/2) - lies on cube's front face plane
    
        # The prism vertices in XY cross-section
        # Place at the corner of the cube
        x0 = L / 2
        y0 = -L / 2
    
        # Right triangle vertices
        v1 = (x0, y0)
        v2 = (x0 + tri_leg, y0)
        v3 = (x0, y0 + tri_leg)
    
        # Create the triangular prism
        # Build the cross-section as a closed wire, then extrude
        prism = (
            cq.Workplane("XY")
            .moveTo(v1[0], v1[1])
            .lineTo(v2[0], v2[1])
            .lineTo(v3[0], v3[1])
            .close()
            .extrude(tri_extrusion, combine=False)
        )
    
        # The prism is extruded from z=0 to z=tri_extrusion
        # The cube is centered at z=0, so it goes from -L/2 to L/2
        # We need to shift the prism down by L/2 so it aligns with the cube in Z
        prism = prism.translate((0, 0, -L/2))
    
        # Combine both shapes into a single compound
        result = cube.union(prism)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00017291/gpt_generated.stl')
