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
        # Create the first (larger) rectangle
        base = cq.Workplane("XY").rect(50, 30).extrude(5)
    
        # Create the second (smaller) rectangle
        small_rect = cq.Workplane("XY").rect(20, 15).extrude(5)
    
        # Position the smaller rectangle so its left edge touches the base's right edge
        # Base right edge is at x=25, small rect is 20mm wide so its center should be at 25 + 10 = 35
        # Vertical position remains the same (midpoint aligned)
        positioned_rect = small_rect.translate((35, 7.5, 0))
    
        # Combine both rectangles
        final_result = base.union(positioned_rect)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00000960/gpt_generated.stl')
