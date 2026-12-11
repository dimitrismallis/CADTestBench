import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_crescent() -> cq.Workplane:
        # Scale factor
        scale = 10
    
        # Scaled dimensions
        width = 0.75 * scale
        diameter = 0.249945 * scale
        z_offset = 0.125404 * scale
    
        # Create first cylinder
        cylinder1 = cq.Workplane("XY").cylinder(width, diameter/2)
    
        # Create second cylinder offset in Z
        cylinder2 = cq.Workplane("XY").cylinder(width, diameter/2).translate((0, 0, z_offset))
    
        # Subtract cylinder2 from cylinder1 to make crescent
        crescent = cylinder1.cut(cylinder2)
    
        # Center in Y by moving down half the width
        centered_crescent = crescent.translate((0, -width/2, 0))
    
        return centered_crescent
    
    final_result = create_crescent()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00673733/gpt_generated.stl')
