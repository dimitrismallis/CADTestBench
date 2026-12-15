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
        rect_length = 90   # along X axis
        rect_width = 30    # along Y axis (length ≈ 3× width)
        rect_height = 10   # extrusion height of rectangle
    
        # Right square: side=20, area=400
        right_side = 20
        right_height = 16  # extrusion height
    
        # Left square: area = 25% of right (75% smaller), so area=100, side=10
        left_side = 10
        left_height = 8    # extrusion height (half of right)
    
        # Rectangle centered at origin
        rect = cq.Workplane("XY").box(rect_length, rect_width, rect_height, centered=(True, True, False))
    
        # Right square: connected to right edge of rectangle (x = rect_length/2)
        # The square extends from x = rect_length/2 to x = rect_length/2 + right_side
        right_square = (
            cq.Workplane("XY")
            .box(right_side, right_side, right_height, centered=(False, True, False))
            .translate((rect_length / 2, 0, 0))
        )
    
        # Left square: connected to left edge of rectangle (x = -rect_length/2)
        # The square extends from x = -rect_length/2 - left_side to x = -rect_length/2
        left_square = (
            cq.Workplane("XY")
            .box(left_side, left_side, left_height, centered=(False, True, False))
            .translate((-rect_length / 2 - left_side, 0, 0))
        )
    
        # Combine all parts
        result = rect.union(right_square).union(left_square)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00009529/gpt_generated.stl')
