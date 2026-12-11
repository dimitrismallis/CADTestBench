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
        # Define the dimensions
        horizontal_length = 0.024896
        vertical_length = 0.752339
        extrude_depth = 0.018672
    
        # Create the L-shaped profile using Fluent API
        result = (
            cq.Workplane("XY")
            # Start at origin
            .moveTo(0, 0)
            # Draw horizontal section
            .lineTo(horizontal_length, 0)
            # Add curved vertical section with spline
            .spline(
                [(horizontal_length, vertical_length * 0.3),  # Control point
                 (horizontal_length * 0.8, vertical_length * 0.6),  # Control point
                 (horizontal_length * 0.5, vertical_length)]  # End point
            )
            # Add straight vertical section
            .lineTo(0, vertical_length)
            # Close back to origin
            .close()
            # Extrude to create 3D object
            .extrude(extrude_depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00995733/gpt_generated.stl')
