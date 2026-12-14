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
        # Define the side length of the square
        side_length = 10.0
    
        # Create a square and extrude it
        # Extrusion length is twice the side length
        extrusion_length = 2 * side_length
    
        # Create the model
        result = cq.Workplane("XY").rect(side_length, side_length).extrude(extrusion_length)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00520974/gpt_generated.stl')
