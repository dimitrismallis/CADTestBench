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
        # Convert meters to millimeters
        outer_length = 60  # 0.06m
        outer_width = 60   # 0.06m
        height = 750       # 0.75m
        padding = 4.5      # 0.0045m
    
        # Calculate inner dimensions
        inner_length = outer_length - 2 * padding
        inner_width = outer_width - 2 * padding
    
        # Create the outer box
        outer_box = cq.Workplane("XY").box(outer_length, outer_width, height)
    
        # Create the inner box to be removed
        inner_box = cq.Workplane("XY").box(inner_length, inner_width, height)
    
        # Subtract inner box from outer box to create the pipe
        pipe = outer_box.cut(inner_box)
    
        return pipe
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00670259/gpt_generated.stl')
