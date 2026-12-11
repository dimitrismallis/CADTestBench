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
        # Base rectangle: 1.5 x 0.55102, extruded 0.08347 units
        rect_length = 1.5
        rect_width = 0.55102
        rect_height = 0.08347
    
        # Right square: 0.438776 x 0.438776, extruded 0.280162
        right_sq = 0.438776
        right_height = 0.280162
    
        # Left square: 0.331633 x 0.331633, extruded 0.127551
        left_sq = 0.331633
        left_height = 0.127551
    
        # Create base rectangle centered at origin
        base = cq.Workplane("XY").box(rect_length, rect_width, rect_height, centered=(True, True, False))
    
        # Right square: connected to right edge of rectangle
        # Rectangle right edge is at x = rect_length/2 = 0.75
        # Right square center X = rect_length/2 + right_sq/2
        right_center_x = rect_length / 2 + right_sq / 2
        right_center_y = 0.0
    
        right_square = (
            cq.Workplane("XY")
            .center(right_center_x, right_center_y)
            .box(right_sq, right_sq, right_height, centered=(True, True, False))
        )
    
        # Left square: connected to left edge of rectangle
        # Rectangle left edge is at x = -rect_length/2 = -0.75
        # Left square center X = -rect_length/2 - left_sq/2
        left_center_x = -rect_length / 2 - left_sq / 2
        left_center_y = 0.0
    
        left_square = (
            cq.Workplane("XY")
            .center(left_center_x, left_center_y)
            .box(left_sq, left_sq, left_height, centered=(True, True, False))
        )
    
        # Combine all three parts
        result = base.union(right_square).union(left_square)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00009529/gpt_generated.stl')
