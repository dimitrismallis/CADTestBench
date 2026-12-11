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
        base_radius = 10
        base_height = 15
        top_radius = base_radius / 2  # Half the radius
        top_height = 10
    
        # Create the base cylinder
        result = cq.Workplane("XY").circle(base_radius).extrude(base_height)
    
        # Add the smaller cylinder on top
        result = result.faces(">Z").workplane().circle(top_radius).extrude(top_height)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00995843/gpt_generated.stl')
