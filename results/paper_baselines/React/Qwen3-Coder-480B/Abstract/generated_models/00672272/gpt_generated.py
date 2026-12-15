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
        length = 100.0  # Length of the main rectangle
        width = 20.0    # Width of the main rectangle
        height = 10.0   # Extrusion height of the main rectangle
    
        # Small square dimensions
        sq_width = width
        sq_length = length / 16
        sq_height = height / 3
    
        # Create the main rectangular base
        base = cq.Workplane("XY").box(length, width, height)
    
        # Create first small square and position it on one short edge
        square1 = (cq.Workplane("XY", origin=(0, -(width/2 + sq_width/2), sq_height/2))
                   .box(sq_length, sq_width, sq_height))
    
        # Create second small square and position it on the opposite short edge
        square2 = (cq.Workplane("XY", origin=(0, (width/2 + sq_width/2), sq_height/2))
                   .box(sq_length, sq_width, sq_height))
    
        # Combine all parts
        result = base.union(square1).union(square2)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00672272/gpt_generated.stl')
