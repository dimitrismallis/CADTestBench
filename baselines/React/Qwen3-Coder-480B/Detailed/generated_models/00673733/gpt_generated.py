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
        diameter = 0.249945
        width = 0.75
        z_translation = 0.125404
        y_translation = -width / 2
    
        # Create first cylinder at origin
        cylinder1 = cq.Workplane("XY").cylinder(width, diameter/2)
    
        # Create second cylinder at origin, then translate it in Z direction
        cylinder2 = cq.Workplane("XY").cylinder(width, diameter/2).translate((0, 0, z_translation))
    
        # Subtract second cylinder from first to create crescent
        crescent = cylinder1.cut(cylinder2)
    
        # Translate the result to center it in Y direction
        result = crescent.translate((0, y_translation, 0))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00673733/gpt_generated.stl')
