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
        # Create the first rectangle (10x5)
        rect1 = cq.Workplane("XY").rect(10, 5)
    
        # Create the second, smaller rectangle (4x3)
        rect2 = cq.Workplane("XY").rect(4, 3)
    
        # Position the second rectangle to connect to the right edge of the first one
        # Right edge of first rectangle is at x=5
        # Left edge of second rectangle should be at x=5, so center of second rectangle at x=5+2=7
        # Vertically, centers should align (both at y=0 since rectangles are centered)
        rect2 = rect2.translate((7, 0, 0))
    
        # Extrude both rectangles and combine them
        result = rect1.extrude(1).add(rect2.extrude(1))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00000960/gpt_generated.stl')
