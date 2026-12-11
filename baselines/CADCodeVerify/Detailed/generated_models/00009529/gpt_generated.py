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
        # Base rectangle parameters
        rect_length = 1.5
        rect_width = 0.55102
        rect_height = 0.08347
    
        # Right square parameters (larger)
        sq_right_size = 0.438776
        sq_right_height = 0.280162
    
        # Left square parameters (smaller, 75% less area)
        sq_left_size = 0.331633
        sq_left_height = 0.127551
    
        # Start with the base rectangle, centered at origin
        base = cq.Workplane("XY").box(rect_length, rect_width, rect_height, centered=True)
    
        # Calculate positions for the squares
        # Right square: attach to right edge, centered vertically
        right_x = (rect_length / 2) + (sq_right_size / 2)
        right_y = 0
        right_z = (sq_right_height - rect_height) / 2  # So bottom of square aligns with base
    
        # Left square: attach to left edge, centered vertically
        left_x = -(rect_length / 2) - (sq_left_size / 2)
        left_y = 0
        left_z = (sq_left_height - rect_height) / 2  # So bottom of square aligns with base
    
        # Create right square
        right_square = (
            cq.Workplane("XY")
            .transformed(offset=(right_x, right_y, right_z))
            .box(sq_right_size, sq_right_size, sq_right_height, centered=True)
        )
    
        # Create left square
        left_square = (
            cq.Workplane("XY")
            .transformed(offset=(left_x, right_y, left_z))
            .box(sq_left_size, sq_left_size, sq_left_height, centered=True)
        )
    
        # Combine all parts
        result = base.union(right_square).union(left_square)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00009529/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00009529/gpt_generated.step')
