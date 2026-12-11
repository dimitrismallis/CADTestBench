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
        # Create the base rectangle with specified dimensions
        # Length = 0.9 (X), Width = 1.5 (Y), Height = 0.75 (Z)
        result = cq.Workplane("XY").box(0.9, 1.5, 0.75)
    
        # Select the top face and create a workplane
        # Offset the center by 0.075 units to the left (negative X direction)
        # Then create a hole with diameter 0.45
        result = result.faces(">Z").workplane().center(-0.075, 0).hole(0.45)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00670231/gpt_generated.stl')
