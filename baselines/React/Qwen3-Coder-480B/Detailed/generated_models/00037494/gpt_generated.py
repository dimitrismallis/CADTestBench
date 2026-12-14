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
        outer_size = 0.23077
        inner_size = 0.18462
        extrude_length = 0.75
    
        # Create outer square in XZ plane and extrude along Y-axis
        outer = cq.Workplane("XZ").rect(outer_size, outer_size).extrude(extrude_length)
    
        # Create inner square (hole) in XZ plane and extrude negatively along Y-axis
        inner = cq.Workplane("XZ").rect(inner_size, inner_size).extrude(extrude_length)
    
        # Cut the inner square from the outer square to create the pipe
        result = outer.cut(inner)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00037494/gpt_generated.stl')
