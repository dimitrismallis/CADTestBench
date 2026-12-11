import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Original dimensions
        length = 80.0
        width = 20.0
        height = 20.0
    
        # Cutout dimensions
        cut_length = length / 4   # 1/4th the length = 20
        cut_width = width          # same width = 20
        cut_height = height * 3/4  # 3/4th the height = 15
    
        # Create the main rectangular prism centered at origin
        # It spans: x from -40 to +40, y from -10 to +10, z from -10 to +10
        main_box = cq.Workplane("XY").box(length, width, height)
    
        # Create the cutout box
        # Position it on the right side (max X), aligned to the top (max Z)
        # Right side: x from (length/2 - cut_length) to length/2 = x from 20 to 40
        # Top aligned: z from (height/2 - cut_height) to height/2 = z from -5 to 10
        # Center of cutout:
        cut_x = length/2 - cut_length/2   # center x = 40 - 10 = 30
        cut_y = 0                           # same center y
        cut_z = height/2 - cut_height/2    # center z = 10 - 7.5 = 2.5
    
        cutout = cq.Workplane("XY").box(cut_length, cut_width, cut_height).translate((cut_x, cut_y, cut_z))
    
        # Subtract the cutout from the main box
        result = main_box.cut(cutout)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00031637/gpt_generated.stl')
