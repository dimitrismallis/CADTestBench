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
        length = 1.09115
        width = 1.5
        height_block = 0.361568
        diameter = 0.427203
        height_cylinder = 0.271176
    
        # Create the rectangular block
        block = cq.Workplane("XY").rect(length, width).extrude(height_block)
    
        # Add the cylinder on top of the block
        cylinder = block.faces(">Z").workplane().circle(diameter/2).extrude(height_cylinder)
    
        return cylinder
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00681754/gpt_generated.stl')
