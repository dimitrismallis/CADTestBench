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
        # Define parameters
        rect_width = 30
        rect_length = 90  # 3 times the width
        rect_height = 15
    
        # Square parameters
        # Let's make the right square have area 64, then left square has area 16 (75% smaller)
        right_square_side = 8   # Area = 64
        left_square_side = 4    # Area = 16
    
        # Height parameters
        left_square_height = 20
        right_square_height = 40  # Twice the left square height
    
        # Create the main rectangle
        rectangle = cq.Workplane("XY").box(rect_length, rect_width, rect_height)
    
        # Add left square (on the left side of rectangle)
        left_square = (
            cq.Workplane("XY")
            .box(left_square_side, left_square_side, left_square_height)
            .translate((-rect_length/2 - left_square_side/2, 0, (left_square_height - rect_height)/2))
        )
    
        # Add right square (on the right side of rectangle)
        right_square = (
            cq.Workplane("XY")
            .box(right_square_side, right_square_side, right_square_height)
            .translate((rect_length/2 + right_square_side/2, 0, (right_square_height - rect_height)/2))
        )
    
        # Combine all parts
        result = rectangle.union(left_square).union(right_square)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00009529/gpt_generated.stl')
