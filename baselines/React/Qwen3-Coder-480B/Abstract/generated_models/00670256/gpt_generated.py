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
        outer_length = 50
        outer_width = 30
        outer_height = 20
    
        wall_thickness = 3
    
        inner_length = outer_length - 2 * wall_thickness
        inner_width = outer_width - 2 * wall_thickness
        inner_height = outer_height
    
        # Create the outer box
        outer_box = cq.Workplane("XY").box(outer_length, outer_width, outer_height)
    
        # Create the inner box to be removed
        inner_box = cq.Workplane("XY").box(inner_length, inner_width, inner_height)
    
        # Cut the inner box from the outer box to create the pipe
        pipe = outer_box.cut(inner_box)
    
        return pipe
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00670256/gpt_generated.stl')
