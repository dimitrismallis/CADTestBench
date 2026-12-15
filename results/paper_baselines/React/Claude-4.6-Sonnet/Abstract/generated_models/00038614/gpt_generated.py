import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Frame parameters
        outer_size = 100.0    # outer dimension of the frame (mm)
        frame_width = 15.0    # width of the frame border
        frame_height = 10.0   # thickness/height of the frame
    
        inner_size = outer_size - 2 * frame_width  # inner opening size
    
        # Create the outer square
        outer = cq.Workplane("XY").rect(outer_size, outer_size).extrude(frame_height)
    
        # Subtract the inner square to create the frame opening
        result = (
            outer
            .faces(">Z")
            .workplane()
            .rect(inner_size, inner_size)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00038614/gpt_generated.stl')
