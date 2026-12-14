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
        # Calculate radius for circumscribed octagon with given side length
        side_length = 1.00328
        radius = side_length / (2 * math.sin(math.pi/8))
    
        # Create octagon and extrude
        octagon = (
            cq.Workplane("XY")
            .polygon(8, 2 * radius)  # diameter = 2 * radius
            .extrude(0.271665)
        )
    
        # Apply transformations
        octagon = (
            octagon
            .rotate((0, 0, 0), (0, 0, 1), 22.4)  # Rotate 22.4° around Z-axis
            .rotate((0, 0, 0), (1, 0, 0), -90)   # Rotate -90° around X-axis
            .translate((-0.176576, 0, 0.286546)) # Move to final position
        )
    
        return octagon
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00670441/gpt_generated.stl')
