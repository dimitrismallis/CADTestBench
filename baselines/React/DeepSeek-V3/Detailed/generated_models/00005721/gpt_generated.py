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
        length = 1.5  # base length
        width = 0.73113  # height from base to apex
        depth = 0.00472  # extrusion depth
    
        # Create the triangle using line drawing commands
        triangle = (
            cq.Workplane("XY")
            .moveTo(0, width/2)           # Start at apex
            .lineTo(-length/2, -width/2)  # Draw to left base vertex
            .lineTo(length/2, -width/2)   # Draw to right base vertex
            .close()                      # Close back to start
            .extrude(depth)               # Extrude to specified depth
        )
    
        return triangle
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00005721/gpt_generated.stl')
