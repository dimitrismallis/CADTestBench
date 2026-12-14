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
        length = 80.0   # X dimension
        width = 50.0    # Y dimension
        height = 10.0   # Z dimension
        hole_radius = 8.0  # hole radius
    
        # Offset the hole slightly to the left (negative X direction)
        # Center is at (0,0), shift left by 10mm (about 1/8 of the length)
        hole_offset_x = -10.0
    
        # Create the rectangle and extrude it
        result = (
            cq.Workplane("XY")
            .rect(length, width)
            .extrude(height)
            # Select the top face and create a workplane
            .faces(">Z")
            .workplane()
            # Move to the offset position (slightly left of center)
            .center(hole_offset_x, 0)
            # Create the circular hole through the entire solid
            .hole(hole_radius * 2)  # hole() takes diameter
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00670231/gpt_generated.stl')
