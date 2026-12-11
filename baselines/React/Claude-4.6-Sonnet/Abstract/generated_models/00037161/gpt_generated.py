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
        square_size = 50.0      # Square side length
        square_thickness = 5.0  # Thickness of the square plate
    
        rect_width = 10.0       # Tiny rectangle width
        rect_height = 5.0       # Tiny rectangle height
    
        # Create the square plate
        square = cq.Workplane("XY").box(square_size, square_size, square_thickness)
    
        # Cut a small rectangle through the center
        result = (
            square
            .faces(">Z")
            .workplane()
            .rect(rect_width, rect_height)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00037161/gpt_generated.stl')
