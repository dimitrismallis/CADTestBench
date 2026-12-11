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
        square_length = 1.1056
        square_width = 1.22951
        rect_length = 1.76342
        rect_width = 0.368852
        rect_height = 2 * rect_width  # Height is twice width as specified
        extrude_depth = 0.122951
    
        # Create base square
        base = cq.Workplane("XY").rect(square_length, square_width).extrude(extrude_depth)
    
        # Create left rectangle (centered vertically, aligned with left edge)
        left_rect = (cq.Workplane("XY")
                    .moveTo(-square_length/2 - rect_length/2, 0)
                    .rect(rect_length, rect_width)
                    .extrude(rect_height))
    
        # Create right rectangle (centered vertically, aligned with right edge)
        right_rect = (cq.Workplane("XY")
                     .moveTo(square_length/2 + rect_length/2, 0)
                     .rect(rect_length, rect_width)
                     .extrude(rect_height))
    
        # Combine all parts
        result = base.union(left_rect).union(right_rect)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00997065/gpt_generated.stl')
