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
        # Parameters
        base_length = 30  # Base length for all triangles
        center_height = 25.98  # Height of equilateral triangle (sqrt(3)/2 * base_length)
        side_height = 20  # Height of side triangles
    
        # Create the profile
        profile = (
            cq.Workplane("XY")
            # Left scalene triangle
            .moveTo(-base_length, 0)
            .lineTo(0, 0)
            .lineTo(-base_length/2, side_height)
            .close()
            # Center equilateral triangle
            .moveTo(0, 0)
            .lineTo(base_length, 0)
            .lineTo(base_length/2, center_height)
            .close()
            # Right scalene triangle
            .moveTo(base_length, 0)
            .lineTo(2*base_length, 0)
            .lineTo(1.5*base_length, side_height)
            .close()
        )
    
        # Extrude the profile to create 3D object
        result = profile.extrude(10)  # 10mm depth
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00671898/gpt_generated.stl')
