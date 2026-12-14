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
        length = 1.05964
        width = 0.56859
        height = 0.26362
    
        # Cut-out dimensions
        cut_length = length / 4   # ~0.26491
        cut_height = height * 3 / 4  # ~0.19772
        cut_width = width  # same as original
    
        # Create the main rectangular prism centered at origin
        main_box = cq.Workplane("XY").box(length, width, height)
    
        # Create the cut-out box
        # Position it on the right side (max X), aligned with bottom (min Z)
        # Main box spans: X from -length/2 to +length/2
        #                 Y from -width/2 to +width/2
        #                 Z from -height/2 to +height/2
    
        # Cut-out should be at the right side:
        # X: from (length/2 - cut_length) to length/2
        # Y: full width
        # Z: from -height/2 to (-height/2 + cut_height) [bottom portion]
    
        # Center of cut-out box:
        cut_x = length/2 - cut_length/2
        cut_y = 0
        cut_z = -height/2 + cut_height/2
    
        cut_box = (
            cq.Workplane("XY")
            .box(cut_length, cut_width, cut_height)
            .translate((cut_x, cut_y, cut_z))
        )
    
        # Subtract the cut-out from the main box
        result = main_box.cut(cut_box)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00031637/gpt_generated.stl')
