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
        base_length = 50
        base_width = 30
        base_height = 10
    
        top_length = base_length  # Same length
        top_width = 20  # Smaller width
        top_height = base_height  # Same height
    
        # Create the base rectangle and extrude
        base = cq.Workplane("XY").rect(base_length, base_width).extrude(base_height)
    
        # Create the top rectangle, centered on the base, and extrude
        # Move to the top face of the base and create a new workplane
        result = base.faces(">Z").workplane().rect(top_length, top_width).extrude(top_height)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00984833/gpt_generated.stl')
