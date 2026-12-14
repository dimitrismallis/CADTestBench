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
        # Rhombus parameters
        half_width = 20   # half of horizontal diagonal
        half_height = 12  # half of vertical diagonal
        extrude_height = 10  # extrusion height
    
        # Define the four vertices of the rhombus
        # Top, Right, Bottom, Left (diamond orientation)
        top    = (0, half_height)
        right  = (half_width, 0)
        bottom = (0, -half_height)
        left   = (-half_width, 0)
    
        # Create the rhombus by drawing lines between the four vertices
        result = (
            cq.Workplane("XY")
            .moveTo(*left)
            .lineTo(*top)
            .lineTo(*right)
            .lineTo(*bottom)
            .close()
            .extrude(extrude_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00038438/gpt_generated.stl')
