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
        main_length = 0.636792
        main_width = 0.56638
        side_length = main_length + 0.113207 * 2  # 0.863206
        side_width = 0.141509
        height = 0.099057
        hole_diameter = 0.318396
    
        # Create main rectangle and extrude
        main_rect = cq.Workplane("XY").rect(main_length, main_width).extrude(height)
    
        # Create side rectangles and extrude
        # Top side rectangle
        top_side = cq.Workplane("XY").center(0, (main_width + side_width) / 2).rect(side_length, side_width).extrude(height)
    
        # Bottom side rectangle
        bottom_side = cq.Workplane("XY").center(0, -(main_width + side_width) / 2).rect(side_length, side_width).extrude(height)
    
        # Union all parts together
        combined_shape = main_rect.union(top_side).union(bottom_side)
    
        # Cut circular hole through center
        result = combined_shape.faces(">Z").workplane().hole(hole_diameter)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00997071/gpt_generated.stl')
