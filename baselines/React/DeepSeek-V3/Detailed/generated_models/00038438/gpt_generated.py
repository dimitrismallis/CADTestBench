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
        length = 0.375
        width = 0.11438
        height = 0.75
    
        # Create the rhombus shape using line drawing
        result = (
            cq.Workplane("XY")
            .moveTo(0, width/2)          # Start at top vertex
            .lineTo(length/2, 0)         # To right vertex
            .lineTo(0, -width/2)         # To bottom vertex
            .lineTo(-length/2, 0)        # To left vertex
            .close()                     # Close the shape back to start
            .extrude(height)             # Extrude to final height
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00038438/gpt_generated.stl')
