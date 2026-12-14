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
        base = 0.20312
        height = 0.20312
        extrusion_height = 0.75
    
        # Create right triangle profile and extrude
        triangle = (
            cq.Workplane("XY")
            .moveTo(0, 0)  # Start at origin
            .lineTo(base, 0)  # Draw base
            .lineTo(0, height)  # Draw height
            .close()  # Close back to origin
            .extrude(extrusion_height)  # Extrude to create prism
            .rotate((0,0,0), (0,1,0), -90)  # Rotate -90° around Y-axis
            .rotate((0,0,0), (1,0,0), 90)  # Additional 90° around X-axis to make extrusion face forward
        )
    
        return triangle
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00001977/gpt_generated.stl')
