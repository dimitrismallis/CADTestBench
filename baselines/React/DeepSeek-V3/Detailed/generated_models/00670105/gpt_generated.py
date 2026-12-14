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
        # Dimensions
        rect_length = 0.477273
        rect_height = 0.2727275
        triangle_base = 0.204545
        extrusion_width = 0.75
    
        # Calculate triangle position (centered on rectangle)
        triangle_offset = (rect_length - triangle_base) / 2
    
        # Create the pentagon profile
        pentagon = (
            cq.Workplane("XY")
            # Start at bottom left corner
            .moveTo(-rect_length/2, 0)
            # Draw rectangle base
            .hLine(rect_length)  # Bottom edge
            .vLine(rect_height)  # Right side
            .hLine(-triangle_offset)  # Move to triangle start
            # Draw triangle top
            .lineTo(0, rect_height + triangle_base)  # Apex (height = base for equilateral proportion)
            .lineTo(-rect_length/2, rect_height)  # Left side of triangle
            .close()  # Complete the pentagon
        )
    
        # Extrude to create the prism
        prism = pentagon.extrude(extrusion_width)
    
        return prism
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00670105/gpt_generated.stl')
