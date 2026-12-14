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
        # Create the cube
        cube_size = 0.747683
        cube = cq.Workplane("XY").box(cube_size, cube_size, cube_size)
    
        # Create the triangular prism (1/4th size of cube)
        prism_size = 0.498375
        prism = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(prism_size, 0)
            .lineTo(0, prism_size)
            .close()
            .extrude(cube_size)
        )
    
        # Position the prism to perfectly align two edges with the cube
        # X-aligned edge at cube's max X, Z-aligned edge at cube's min Z
        prism = prism.translate((cube_size/2, 0, -cube_size/2))
    
        # Combine both shapes
        combined = cube.add(prism)
        return combined
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00017291/gpt_generated.stl')
