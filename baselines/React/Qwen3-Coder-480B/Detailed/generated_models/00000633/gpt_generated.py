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
        length = 0.75
        width = 0.1875
        height = 0.00391
        hole_diameter = 0.12512
    
        # Create rectangular block
        block = cq.Workplane("XY").box(length, width, height)
    
        # Add circular hole through the center
        result = block.faces(">Z").workplane().hole(hole_diameter)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00000633/gpt_generated.stl')
