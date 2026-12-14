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
        outer_size = 20.0  # Outer square dimension
        inner_size = 16.0  # Inner square dimension (wall thickness = 2mm)
        length = 50.0      # Length of pipe along Y-axis
    
        # Create the outer square in X-Z plane and extrude along Y-axis
        outer_pipe = cq.Workplane("XZ").rect(outer_size, outer_size).extrude(length)
    
        # Create the inner square (slightly smaller) and extrude negatively to create hole
        inner_cut = cq.Workplane("XZ").rect(inner_size, inner_size).extrude(length)
    
        # Cut the inner square from the outer pipe
        pipe = outer_pipe.cut(inner_cut)
    
        return pipe
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00037494/gpt_generated.stl')
