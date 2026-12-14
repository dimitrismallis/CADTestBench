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
        # Main dimensions
        block_length = 0.5
        block_width = 0.5
        block_height = 0.633333
    
        # Cylinder dimensions
        cyl_diameter = 0.316667
        cyl_height = 0.116667
    
        # Cavity dimensions
        cavity_length = 0.411666
        cavity_width = 0.411666
        cavity_depth = 0.533333
        cavity_recess = 0.05
    
        # Create main block
        block = cq.Workplane("XY").box(block_length, block_width, block_height, centered=(True, True, False))
    
        # Add cylinder on top
        block = block.faces(">Z").workplane().circle(cyl_diameter/2).extrude(cyl_height)
    
        # Create cavity (smaller block to subtract)
        cavity = cq.Workplane("XY").box(cavity_length, cavity_width, cavity_depth, centered=(True, True, False))
    
        # Position cavity and subtract from main block
        block = block.cut(cavity.translate((0, 0, -cavity_depth + cavity_recess)))
    
        # Move entire model down so base is at Z=0
        block = block.translate((0, 0, -block_height))
    
        return block
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00520726/gpt_generated.stl')
