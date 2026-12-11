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
        # Create base cylinder with larger dimensions
        result = cq.Workplane("XY").cylinder(30, 15)  # 30mm tall, 15mm radius
    
        # Add flange with improved features
        result = (
            result.faces(">Z").workplane()  # Select top face
            .circle(25)                     # Larger flange (25mm radius)
            .extrude(8)                     # Thicker flange (8mm)
            .faces(">Z").edges().chamfer(2) # Chamfer top edge
            .faces("<Z[-2]").fillet(3)      # Fillet between flange and cylinder
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00982481/gpt_generated.stl')
