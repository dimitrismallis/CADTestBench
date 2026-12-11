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
        # Parameters
        base_diameter = 0.681818
        base_height = 0.681818
        top_diameter = 1.5
        top_height = 0.252273
    
        # Create base cylinder
        result = cq.Workplane("XY").circle(base_diameter/2).extrude(base_height)
    
        # Move to top of base cylinder and create the larger top segment
        result = result.faces(">Z").workplane().circle(top_diameter/2).extrude(top_height)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00982481/gpt_generated.stl')
