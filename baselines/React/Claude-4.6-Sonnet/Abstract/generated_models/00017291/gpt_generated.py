import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Large cube: 40x40x40, placed with one corner at origin
        cube_size = 40.0
    
        # Prism is 1/4th the size: 10x10x10
        prism_size = cube_size / 4  # = 10
    
        # Create the large cube (centered=False so it goes from 0,0,0 to 40,40,40)
        cube = cq.Workplane("XY").box(cube_size, cube_size, cube_size, centered=False)
    
        # Create the right triangular prism
        # Right triangle cross-section in XY plane with legs along X and Y
        # Right angle at (0, 0), legs to (prism_size, 0) and (0, prism_size)
        # Placed on top of the cube (z = cube_size), extruded upward by prism_size
        # Two edges of the prism base align with two edges of the cube's top face:
        #   - Prism edge (0,0,40)→(10,0,40) aligns with cube top edge (0,0,40)→(40,0,40)
        #   - Prism edge (0,0,40)→(0,10,40) aligns with cube top edge (0,0,40)→(0,40,40)
    
        prism = (
            cq.Workplane("XY")
            .workplane(offset=cube_size)  # Start at z = cube_size (top of cube)
            .moveTo(0, 0)
            .lineTo(prism_size, 0)
            .lineTo(0, prism_size)
            .close()
            .extrude(prism_size)
        )
    
        # Combine both shapes into a compound (touching but not merged)
        result = cube.union(prism)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00017291/gpt_generated.stl')
