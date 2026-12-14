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
        # Define parameters
        square_size = 50.0      # 50mm x 50mm square
        extrusion_height = 200.0  # Extensive extrusion of 200mm
    
        # Create a square on the XY plane and extrude it extensively
        result = (
            cq.Workplane("XY")
            .rect(square_size, square_size)   # Draw a square (rectangle with equal sides)
            .extrude(extrusion_height)         # Perform extensive extrusion upward along Z
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00008835/gpt_generated.stl')
