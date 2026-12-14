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
        # Define parameters for the pipe
        length = 100.0
        outer_width = 20.0
        outer_height = 10.0
        wall_thickness = 2.0
    
        # Create the outer rectangular box (fully centered)
        outer_box = cq.Workplane("XY").box(length, outer_width, outer_height)
    
        # Calculate inner dimensions
        inner_width = outer_width - 2 * wall_thickness
        inner_height = outer_height - 2 * wall_thickness
    
        # Create the inner box to be cut out (fully centered)
        inner_box = cq.Workplane("XY").box(length, inner_width, inner_height)
    
        # Cut the inner box from the outer box to create the pipe
        pipe = outer_box.cut(inner_box)
    
        return pipe
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00670259/gpt_generated.stl')
