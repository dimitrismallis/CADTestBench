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
        # Define parameters for the main rectangular prism
        length = 100.0  # Length of main prism
        width = 20.0    # Width of main prism
        height = 40.0   # Height of main prism
    
        # Calculate cutout dimensions
        cutout_length = length / 4
        cutout_width = width
        cutout_height = height * 3 / 4
    
        # Create the main rectangular prism
        main_prism = cq.Workplane("XY").box(length, width, height)
    
        # Create the cutout rectangular prism
        # Position it on the right side (positive X direction)
        cutout_prism = (
            cq.Workplane("XY")
            .box(cutout_length, cutout_width, cutout_height)
            .translate((length/2 - cutout_length/2, 0, 0))  # Position on right side
        )
    
        # Cut the cutout from the main prism
        result = main_prism.cut(cutout_prism)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00031637/gpt_generated.stl')
