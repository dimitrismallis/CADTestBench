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
        # Create first cylinder (base)
        result = cq.Workplane("XY").cylinder(5, 20)  # height 5mm, radius 20mm
    
        # Create second cylinder in center and extrude higher
        result = result.faces(">Z").workplane().cylinder(10, 10)  # height 10mm, radius 10mm
    
        # Cut rectangular slot on right side of second cylinder
        result = (
            result.faces(">Z[-2]")  # Select top face of first cylinder
            .workplane()
            .transformed(offset=(10, 0, 0))  # Move to edge of second cylinder (radius 10mm)
            .rect(6, 4)  # 6mm wide, 4mm tall rectangle
            .cutBlind(5)  # Cut exactly through first cylinder's height
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00520671/gpt_generated.stl')
