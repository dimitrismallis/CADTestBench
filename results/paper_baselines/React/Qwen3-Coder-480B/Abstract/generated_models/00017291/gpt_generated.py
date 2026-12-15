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
        # Define sizes
        cube_size = 40
        prism_size = cube_size / 4  # 1/4th the size
    
        # Create the large cube
        cube = cq.Workplane("XY").box(cube_size, cube_size, cube_size)
    
        # Create the right triangular prism
        # Start with a right triangle in the XY plane with right angle at origin
        # Legs along +X and +Y axes
        triangle_points = [
            (0, 0),
            (prism_size, 0),
            (0, prism_size)
        ]
    
        # Create the triangular base and extrude to form the prism
        prism = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(prism_size, 0)
            .lineTo(0, prism_size)
            .close()
            .extrude(prism_size)
        )
    
        # Position the prism so that:
        # 1. The right-angle vertex of the triangle is at the bottom-left corner of the cube
        # 2. The triangular face is flush against the front face of the cube (+Y direction)
        # 3. The base of the prism aligns with the base of the cube
        prism = prism.translate((
            -cube_size/2,      # Align with left edge of cube
            cube_size/2,       # Flush against front face of cube
            -cube_size/2       # Align with bottom of cube
        ))
    
        # Combine both shapes
        result = cube.add(prism)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00017291/gpt_generated.stl')
