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
        base_size = 50.0
        height = 30.0
        small_size = base_size / 5.0
    
        # Create the main block
        result = cq.Workplane("XY").box(base_size, base_size, height, centered=False)
    
        # Move to the top face and create the negative extrusion
        result = result.faces(">Z").workplane()
    
        # Position the smaller square at the top-right corner
        # The small square should go from (40,40) to (50,50) to align top-right corners
        # So we center at (45,45) for a 10x10 rectangle
        result = result.center(base_size - small_size/2, base_size - small_size/2).rect(small_size, small_size).cutBlind(-height)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00520976/gpt_generated.stl')
