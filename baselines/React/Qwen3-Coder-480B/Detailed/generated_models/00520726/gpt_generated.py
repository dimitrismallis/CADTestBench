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
        block_length = 0.5
        block_width = 0.5
        block_height = 0.633333
    
        cylinder_height = 0.116667
        cylinder_diameter = 0.316667
    
        cavity_length = 0.411666
        cavity_width = 0.411666
        cavity_depth = 0.533333
        cavity_recess = 0.05
    
        # Create the main rectangular block
        # Position it so the bottom is at z=0
        block = cq.Workplane("XY").box(block_length, block_width, block_height, centered=(True, True, False))
    
        # Add the cylinder on top, centered
        result = block.faces(">Z").workplane().circle(cylinder_diameter/2).extrude(cylinder_height)
    
        # Create the cavity from the bottom
        # Create a workplane at the cavity start position (0.05 units above bottom)
        cavity = cq.Workplane("XY", origin=(0, 0, cavity_recess)).box(
            cavity_length, cavity_width, cavity_depth, centered=(True, True, False)
        )
    
        # Cut the cavity from the result
        result = result.cut(cavity)
    
        # The model is already positioned with bottom at z=0, so no additional translation needed
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00520726/gpt_generated.stl')
