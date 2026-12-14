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
        length = 1.05964
        width = 0.56859
        height = 0.26362
    
        # Cut-out dimensions
        cut_length = length / 4
        cut_height = height * 0.75
    
        # Create main rectangular prism
        main_box = cq.Workplane("XY").box(length, width, height)
    
        # Create cut-out box positioned flush with the right side
        # Position is calculated as (length/2 - cut_length, 0, 0) to make it flush
        cut_box = (cq.Workplane("XY")
                   .transformed(offset=(length/2 - cut_length, 0, 0))
                   .box(cut_length, width, cut_height))
    
        # Cut the smaller box from the main box
        result = main_box.cut(cut_box)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00031637/gpt_generated.stl')
