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
        # Book dimensions
        length = 0.46077
        width = 0.75
        thickness = 0.048077 * 1.5  # Slightly thicker for visibility
        angle = 135  # More natural open book angle
    
        # Create first cover (left side) - positioned to meet at Y-axis
        left_cover = (
            cq.Workplane("XY")
            .box(length, width, thickness, centered=(False, True, True))
            .translate((-length/2, 0, 0))
        )
    
        # Create second cover (right side) and rotate it
        right_cover = (
            cq.Workplane("XY")
            .box(length, width, thickness, centered=(False, True, True))
            .rotate((0, 0, 0), (0, 1, 0), angle)
            .translate((length/2 * math.cos(math.radians(angle)), 
                       0, 
                       length/2 * math.sin(math.radians(angle))))
        )
    
        # Combine both covers
        final_book = left_cover.union(right_cover)
    
        return final_book
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00681053/gpt_generated.stl')
