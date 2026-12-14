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
        height = 0.09494
        outer_diameter = 1.5
        inner_diameter = 0.93038
    
        # Create cylinder
        cylinder = cq.Workplane("XY").cylinder(height, outer_diameter/2)
    
        # Create central hole
        result = cylinder.faces(">Z").workplane().hole(inner_diameter)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00003801/gpt_generated.stl')
