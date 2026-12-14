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
        # Create the base square with dimensions 1.5 x 1.5 x 0.0255
        base = cq.Workplane("XY").box(1.5, 1.5, 0.0255)
    
        # Create a smaller rectangular hole in the center
        # Select the top face, create a workplane, draw the rectangle and cut through all
        result = base.faces(">Z").workplane().rect(0.12, 0.24).cutThruAll()
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00037161/gpt_generated.stl')
