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
        length = 1.05964
        width = 0.56859
        height = 0.26362
    
        # Cut-out dimensions
        cut_length = 0.206758  # As specified in the prompt
        cut_width = width      # Same as original
        cut_height = 0.186082  # As specified in the prompt
    
        # Create the main rectangular prism
        main_prism = cq.Workplane("XY").box(length, width, height)
    
        # Create the cut-out rectangular prism
        # Position it so it's aligned with the right side of the main prism
        # Since the main prism is centered, its right edge is at x = length/2
        # The cut-out should be positioned so its left face is at x = length/2
        # This means the center of the cut-out should be at x = length/2 + cut_length/2
        cut_prism = (
            cq.Workplane("XY")
            .box(cut_length, cut_width, cut_height)
            .translate((length/2 + cut_length/2, 0, 0))
        )
    
        # Cut the smaller prism from the main prism
        result = main_prism.cut(cut_prism)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00031637/gpt_generated.stl')
