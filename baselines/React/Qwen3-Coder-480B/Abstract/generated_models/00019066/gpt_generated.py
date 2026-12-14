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
        width = 20.0
        length = 1.5 * width  # 30.0
        base_height = 2.0
        rod_width = 2.0
        rod_length = 2.0
        rod_height = 3.0 * length  # 90.0
    
        # Create base rectangle (centered at origin)
        base = cq.Workplane("XY").box(length, width, base_height)
    
        # Add rod at the corner (max X, max Y)
        result = (base.faces(">Z")
                  .workplane()
                  .center(length/2 - rod_width/2, width/2 - rod_length/2)  # Position at corner
                  .box(rod_width, rod_length, rod_height, centered=True))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00019066/gpt_generated.stl')
