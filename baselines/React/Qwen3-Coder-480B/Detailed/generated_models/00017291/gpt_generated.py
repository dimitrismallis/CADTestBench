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
        # Define dimensions
        cube_size = 0.747683
        prism_base_length = 0.498375
        prism_height = 0.498375
        prism_extrusion_length = cube_size
    
        # Create the cube centered at origin
        cube = cq.Workplane("XY").box(cube_size, cube_size, cube_size)
    
        # Create the right triangular prism
        # Define the triangular profile in the YZ plane (right triangle with right angle at origin)
        triangle_profile = (
            cq.Workplane("YZ")
            .moveTo(0, 0)
            .lineTo(prism_base_length, 0)
            .lineTo(0, prism_height)
            .close()
        )
    
        # Extrude the triangle along the negative X-axis to create the prism
        prism = triangle_profile.extrude(-prism_extrusion_length)
    
        # Position the prism so that two of its edges align with edges of the cube
        # Place it so that:
        # 1. The right-angle vertex of the triangle is at the (-X, -Y, -Z) corner of the cube
        # 2. The hypotenuse face of the prism touches the -X face of the cube
        # 3. The extrusion is along the X-axis direction (from -X to +X)
    
        # Translate the prism so its right-angle vertex aligns with the cube's corner
        # The prism was created with its right angle at (0,0,0) in YZ plane and extruded in -X direction
        # We need to move it so that this corner aligns with the cube's (-cube_size/2, -cube_size/2, -cube_size/2) corner
        prism = prism.translate((
            -cube_size/2,           # Align the extrusion start with the -X face of cube
            -cube_size/2,           # Align the triangle corner with the -Y face of cube
            -cube_size/2            # Align the triangle corner with the -Z face of cube
        ))
    
        # Combine both shapes
        result = cube.add(prism)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00017291/gpt_generated.stl')
