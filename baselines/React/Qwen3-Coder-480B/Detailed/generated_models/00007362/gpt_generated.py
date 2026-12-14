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
        # Create a rectangular prism with specified dimensions, centered at origin
        length = 0.75
        width = 0.06429
        height = 0.03929
    
        # Using the box function which is centered by default
        result = cq.Workplane("XY").box(length, width, height)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00007362/gpt_generated.stl')
