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
        # Create a large cube (20mm x 20mm x 20mm)
        cube_size = 20
        cube = cq.Workplane("XY").box(cube_size, cube_size, cube_size)
    
        # Create a right triangular prism (1/4th size of cube)
        prism_size = cube_size / 4
        prism = (
            cq.Workplane("XY")
            .polygon(3, prism_size)  # Create equilateral triangle first
            .rotate((0,0,0), (0,0,1), 45)  # Rotate 45° to make it right-angled
            .extrude(prism_size)
        )
    
        # Position the prism so its right angle corner touches the cube
        # and two edges align perfectly with cube edges
        prism = prism.translate((
            cube_size/2,  # X position: right at cube edge
            cube_size/2,  # Y position: right at cube edge
            0             # Z position: same base
        ))
    
        # Combine both shapes
        result = cube.union(prism)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00017291/gpt_generated.stl')
