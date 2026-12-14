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
        # Create the rectangular base
        base_length = 50
        base_width = 20
        base_height = 5
    
        # Create rectangle and extrude
        result = cq.Workplane("XY").rect(base_length, base_width).extrude(base_height)
    
        # Define cylinder parameters
        cylinder_radius = 3
        cylinder_height = 5
    
        # Select the +X end face and create a workplane
        # Place two cylinders using pushPoints at specific locations
        result = (
            result
            .faces(">X")
            .workplane()
            .pushPoints([(-base_width/4, 0), (base_width/4, 0)])  # Two points along the width
            .circle(cylinder_radius)
            .extrude(cylinder_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00986814/gpt_generated.stl')
