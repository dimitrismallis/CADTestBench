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
        # Define rectangle dimensions
        width = 60.0   # mm
        height = 40.0  # mm
        depth = 20.0   # mm (extrusion height)
    
        # Create a rectangle on the XY plane and extrude it
        result = (
            cq.Workplane("XY")
            .rect(width, height)   # Draw a rectangle centered at origin
            .extrude(depth)        # Extrude upward in +Z direction
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00006863/gpt_generated.stl')
