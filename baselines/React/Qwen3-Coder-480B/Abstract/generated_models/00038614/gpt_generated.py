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
        # Define parameters for the frame
        outer_size = 50.0   # Outer dimension of the square frame
        thickness = 5.0     # Thickness of the frame material
        height = 5.0        # Height of the frame
    
        # Calculate inner size to ensure uniform frame thickness
        inner_size = outer_size - 2 * thickness
    
        # Create the frame by making a box and then cutting out the inner portion
        frame = (cq.Workplane("XY")
                 .box(outer_size, outer_size, height)
                 .faces(">Z")
                 .workplane()
                 .rect(inner_size, inner_size)
                 .cutBlind(-height))
    
        return frame
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00038614/gpt_generated.stl')
