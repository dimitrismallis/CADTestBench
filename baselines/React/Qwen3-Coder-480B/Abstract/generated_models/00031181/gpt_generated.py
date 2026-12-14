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
        width = 10.0
        length = 2 * width  # Length is twice the width
    
        # Create a workplane and draw a rectangle with specified dimensions
        # Then extrude it to create a 3D solid
        result = cq.Workplane("XY").rect(length, width).extrude(5)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00031181/gpt_generated.stl')
