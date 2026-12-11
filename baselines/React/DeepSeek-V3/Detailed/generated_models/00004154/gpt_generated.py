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
        length = 0.70588
        width = 0.40809
        height = 0.22059
        fillet_radius = 0.08
    
        # Create box and fillet vertical edges
        box = (
            cq.Workplane("XY")
            .box(length, width, height)
            .edges("|Z")  # Select vertical edges
            .fillet(fillet_radius)
        )
    
        # Translate so base is at origin (move up by half height)
        box = box.translate((0, 0, height/2))
    
        return box
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00004154/gpt_generated.stl')
