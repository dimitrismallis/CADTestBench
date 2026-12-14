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
        outer_length = 0.1875
        outer_width = 0.1875
        height = 0.75
        padding = 0.014063
    
        # Calculate inner dimensions
        inner_length = outer_length - 2 * padding
        inner_width = outer_width - 2 * padding
    
        # Create outer rectangular prism
        outer = cq.Workplane("XY").box(outer_length, outer_width, height)
    
        # Create inner rectangular prism to subtract
        inner = cq.Workplane("XY").box(inner_length, inner_width, height)
    
        # Create pipe by subtracting inner from outer
        pipe = outer.cut(inner)
    
        # Rotate 90 degrees around x-axis
        result = pipe.rotateAboutCenter((1, 0, 0), 90)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00670256/gpt_generated.stl')
