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
        # Central rectangle
        rect_length = 1.5
        rect_width = 0.55102
        rect_height = 0.08347
    
        # Right square
        right_square_side = 0.438776
        right_square_height = 0.280162
    
        # Left square
        left_square_side = 0.331633
        left_square_height = 0.127551
    
        # Create central rectangle (centered at origin)
        rectangle = cq.Workplane("XY").box(rect_length, rect_width, rect_height)
    
        # Position and create right square
        # Place it at the right end of the rectangle (x = rect_length/2)
        # Align bottom faces (all objects have their bottom at Z=0)
        right_square_x = rect_length/2 + right_square_side/2
        right_square_z = right_square_height/2
        right_square = cq.Workplane("XY").center(right_square_x, 0).box(right_square_side, right_square_side, right_square_height)
    
        # Position and create left square
        # Place it at the left end of the rectangle (x = -rect_length/2)
        # Align bottom faces (all objects have their bottom at Z=0)
        left_square_x = -rect_length/2 - left_square_side/2
        left_square_z = left_square_height/2
        left_square = cq.Workplane("XY").center(left_square_x, 0).box(left_square_side, left_square_side, left_square_height)
    
        # Combine all parts
        result = rectangle.union(right_square).union(left_square)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00009529/gpt_generated.stl')
