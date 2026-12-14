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
        length = 100  # Length of the main rectangle
        width = 10    # Width of the main rectangle
        height = 5    # Extrusion height
    
        cutout_length = length / 4  # 1/4 of the main length
        cutout_width = width / 2    # Half the width for the cutout
        cutout_depth = height / 2   # Half depth cut to make it a proper cutout
    
        # Create the base rectangular object
        base = cq.Workplane("XY").rect(length, width).extrude(height)
    
        # Create a cutout in the bottom right
        # Position the cutout in the bottom right corner
        cutout_x = length/2 - cutout_length/2  # Center of cutout in X
        cutout_y = -width/2 + cutout_width/2   # Center of cutout in Y (bottom)
    
        result = base.faces(">Z").workplane().center(cutout_x, cutout_y).rect(cutout_length, cutout_width).cutBlind(-cutout_depth)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00997068/gpt_generated.stl')
