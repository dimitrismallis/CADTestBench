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
        # Define triangle dimensions
        base_length = 0.150756
        height = 1.5
        base_angle = 89.0  # Degrees - close to but not exactly 90
    
        # Calculate vertex positions for isosceles triangle
        half_base = base_length / 2
        apex_y = height
        offset = height * math.tan(math.radians(90 - base_angle))
    
        # Create the triangle profile with angles close to 90°
        triangle = (
            cq.Workplane("XY")
            .moveTo(-half_base, 0)  # Start at left base vertex
            .lineTo(half_base, 0)   # Draw base
            .lineTo(half_base - offset, apex_y)  # Draw right side to apex with slight angle
            .close()                # Close back to start
        )
    
        # Extrude the triangle to create the 3D object
        extruded = triangle.extrude(0.188445)
    
        return extruded
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00670466/gpt_generated.stl')
