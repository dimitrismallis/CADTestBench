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
        # Create main rectangle
        main_rect = cq.Workplane("XY").box(0.75, 0.75, 0.00195)
    
        # Create and position the smaller rectangle
        # X = main_rect length/2 + small_rect length/2 (to attach to right edge)
        # Y = main_rect height/4 (halfway up the height, accounting for small_rect height)
        # Z = 0 (same height)
        small_rect = (
            cq.Workplane("XY")
            .transformed(offset=(0.75/2 + 0.281257/2, 0.75/4, 0))
            .box(0.281257, 0.0625, 0.00195)
        )
    
        # Combine both rectangles
        final_result = main_rect.union(small_rect)
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00000960/gpt_generated.stl')
