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
        rect_width = 30
        rect_length = 3 * rect_width  # 3:1 length to width ratio
        rect_height = 10
    
        # Create base rectangle
        base = cq.Workplane("XY").rect(rect_length, rect_width).extrude(rect_height)
    
        # Square dimensions
        # Right square will be 1/3 of rectangle width
        right_square_side = rect_width / 3
        # Left square is 75% smaller in area (25% of right square area)
        left_square_side = right_square_side * 0.5  # sqrt(0.25) = 0.5
    
        # Extrusion heights
        left_extrude = 15
        right_extrude = 2 * left_extrude  # 2x height
    
        # Position squares exactly at edges
        left_pos = -rect_length/2 + left_square_side/2
        right_pos = rect_length/2 - right_square_side/2
    
        # Create left square (centered vertically)
        left_square = (cq.Workplane("XY")
                      .rect(left_square_side, left_square_side)
                      .extrude(left_extrude)
                      .translate((left_pos, 0, rect_height)))
    
        # Create right square (centered vertically)
        right_square = (cq.Workplane("XY")
                       .rect(right_square_side, right_square_side)
                       .extrude(right_extrude)
                       .translate((right_pos, 0, rect_height)))
    
        # Combine all parts
        result = base.union(left_square).union(right_square)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00009529/gpt_generated.stl')
