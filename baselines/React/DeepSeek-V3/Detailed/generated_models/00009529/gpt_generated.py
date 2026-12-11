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
        # Base rectangle dimensions
        rect_length = 1.5
        rect_width = 0.55102
        rect_height = 0.08347
    
        # Right square dimensions
        right_square_size = 0.438776
        right_square_height = 0.280162
    
        # Left square dimensions
        left_square_size = 0.331633
        left_square_height = 0.127551
    
        # Create the complete model in one fluent chain
        result = (
            cq.Workplane("XY")
            # Base rectangle
            .rect(rect_length, rect_width)
            .extrude(rect_height)
            # Right square
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .transformed(offset=(rect_length/2 - right_square_size/2, 0, 0))
            .rect(right_square_size, right_square_size)
            .extrude(right_square_height)
            # Left square
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .transformed(offset=(-rect_length/2 + left_square_size/2, 0, 0))
            .rect(left_square_size, left_square_size)
            .extrude(left_square_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00009529/gpt_generated.stl')
