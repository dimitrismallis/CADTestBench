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
        # Define dimensions for each step
        base_length = 30
        base_width = 30
        base_height = 10
    
        middle_length = 20
        middle_width = 20
        middle_height = 10
    
        top_length = 10
        top_width = 10
        top_height = 10
    
        # Create the base step
        pedestal = cq.Workplane("XY").box(base_length, base_width, base_height)
    
        # Add the middle step on top of the base
        middle_step = cq.Workplane("XY").box(middle_length, middle_width, middle_height)
        middle_step = middle_step.translate((0, 0, base_height + middle_height/2))
        pedestal = pedestal.union(middle_step)
    
        # Add the top step on top of the middle step
        top_step = cq.Workplane("XY").box(top_length, top_width, top_height)
        top_step = top_step.translate((0, 0, base_height + middle_height + top_height/2))
        pedestal = pedestal.union(top_step)
    
        return pedestal
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00682075/gpt_generated.stl')
