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
        # Define parameters for the two-step pedestal
        base_length = 50
        base_width = 30
        base_height = 20
    
        step_length = 30
        step_width = 20
        step_height = 15
    
        # Create the base (first step)
        base = cq.Workplane("XY").box(base_length, base_width, base_height)
    
        # Create the top step and position it on top of the base
        top_step = (
            cq.Workplane("XY")
            .box(step_length, step_width, step_height)
            .translate((0, 0, base_height/2 + step_height/2))
        )
    
        # Union the two parts together
        result = base.union(top_step)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00671873/gpt_generated.stl')
