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
        # Define parameters
        main_length = 20
        main_width = 10
        main_height = 5
    
        side_length = 5
        side_width = 10
    
        hole_diameter = 4
    
        # Create main rectangle and extrude
        main_body = cq.Workplane("XY").rect(main_length, main_width).extrude(main_height)
    
        # Create left side rectangle and extrude
        left_side = cq.Workplane("XY").center(-(main_length + side_length)/2, 0).rect(side_length, side_width).extrude(main_height)
    
        # Create right side rectangle and extrude
        right_side = cq.Workplane("XY").center((main_length + side_length)/2, 0).rect(side_length, side_width).extrude(main_height)
    
        # Combine all parts
        result = main_body.union(left_side).union(right_side)
    
        # Create a circular hole through the center
        result = result.faces(">Z").workplane().hole(hole_diameter)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00997071/gpt_generated.stl')
