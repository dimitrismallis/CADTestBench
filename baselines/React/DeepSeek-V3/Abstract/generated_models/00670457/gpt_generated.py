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
        rect_length = 100
        rect_width = 20
        trapezium_top = 10
        trapezium_height = 15
        extrude_height = 10
    
        # Create base rectangle and move to one end to add trapezium
        result = (
            cq.Workplane("XY")
            # Create rectangle
            .rect(rect_length, rect_width)
            .extrude(extrude_height)
            # Move to one end of the rectangle
            .faces(">X").workplane()
            # Create trapezium profile
            .moveTo(0, -rect_width/2)  # Start at bottom corner
            .hLine(rect_width)         # Draw base (same as rectangle width)
            .line(-(rect_width-trapezium_top)/2, trapezium_height)  # Right side
            .hLine(-trapezium_top)     # Draw top
            .close()                   # Close the shape
            # Extrude trapezium same height as rectangle
            .extrude(extrude_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00670457/gpt_generated.stl')
