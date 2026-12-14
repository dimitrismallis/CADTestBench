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
        # Outer trapezoid dimensions
        length = 0.75
        width = 0.340821
        height = 0.031444
        left_margin = 0.117823
        right_margin = 0.16366
    
        # Inner trapezoid offset
        offset = 0.047166
    
        # Calculate inner trapezoid dimensions
        inner_length = length - 2 * offset
        inner_width = width - 2 * offset
        inner_left_margin = left_margin + offset
        inner_right_margin = right_margin + offset
    
        # Create outer trapezoid
        outer = (
            cq.Workplane("XY")
            .moveTo(-length/2 + left_margin, -width/2)
            .lineTo(length/2 - right_margin, -width/2)
            .lineTo(length/2 - right_margin, width/2)
            .lineTo(-length/2 + left_margin, width/2)
            .close()
            .extrude(height)
        )
    
        # Create inner trapezoid (hole) and cut through entire object
        final_result = (
            outer
            .faces(">Z")
            .workplane()
            .moveTo(-inner_length/2 + inner_left_margin, -inner_width/2)
            .lineTo(inner_length/2 - inner_right_margin, -inner_width/2)
            .lineTo(inner_length/2 - inner_right_margin, inner_width/2)
            .lineTo(-inner_length/2 + inner_left_margin, inner_width/2)
            .close()
            .cutThruAll()
        )
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00985482/gpt_generated.stl')
