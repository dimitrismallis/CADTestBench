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
        # Define dimensions
        base_length = 0.307377
        base_width = 0.307377
        base_height = 0.012295
    
        body_length = 0.307377
        body_width = 0.184426
        body_height = 0.737705
    
        # Create the square base on XZ plane
        base = cq.Workplane("XZ").box(base_length, base_height, base_width)
    
        # Create the smaller rectangular body
        body = cq.Workplane("XZ").rect(body_length, body_width).extrude(body_height)
    
        # Move the body up so its bottom aligns with the top of the base
        # Base top is at Y = base_height/2
        # Body bottom when centered is at Y = -body_height/2
        # So we need to move it up by base_height/2 + body_height/2
        body = body.translate((0, base_height/2 + body_height/2, 0))
    
        # Combine both parts
        result = base.union(body)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00522404/gpt_generated.stl')
