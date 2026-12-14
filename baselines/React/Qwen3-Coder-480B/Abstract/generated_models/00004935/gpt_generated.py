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
        # Create a large circle and extrude it
        base_radius = 20
        base_height = 10
    
        # Create smaller circle on top of the first one
        top_radius = 15
        top_height = 8
    
        # Start with XY plane, draw large circle and extrude
        result = cq.Workplane("XY").circle(base_radius).extrude(base_height)
    
        # Move to top face, draw smaller circle and extrude
        result = result.faces(">Z").workplane().circle(top_radius).extrude(top_height)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00004935/gpt_generated.stl')
