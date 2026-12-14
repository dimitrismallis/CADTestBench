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
        # Create the first rectangle with dimensions 0.75 x 0.75 x 0.00195
        rect1_length = 0.75
        rect1_width = 0.75
        rect1_height = 0.00195
    
        # Create the second rectangle with dimensions 0.281257 x 0.0625
        rect2_length = 0.281257
        rect2_width = 0.0625
        rect2_height = 0.00195  # Assuming same height as first rectangle
    
        # Create first rectangle
        rect1 = cq.Workplane("XY").box(rect1_length, rect1_width, rect1_height)
    
        # Create second rectangle positioned to connect to the right edge of the first rectangle,
        # starting halfway up its height
        # Position calculation:
        # Right edge of first rectangle is at x = rect1_length/2
        # Starting halfway up the height means y = rect1_width/2 (since origin is at center)
        # But we need to account for the fact that the second rectangle has its own height
        # The second rectangle should be centered at y = rect1_width/2
        # So its center should be at (rect1_length/2 + rect2_length/2, rect1_width/2)
    
        rect2 = (cq.Workplane("XY")
                 .center(rect1_length/2 + rect2_length/2, rect1_width/2)
                 .box(rect2_length, rect2_width, rect2_height))
    
        # Combine both rectangles
        result = rect1.union(rect2)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00000960/gpt_generated.stl')
