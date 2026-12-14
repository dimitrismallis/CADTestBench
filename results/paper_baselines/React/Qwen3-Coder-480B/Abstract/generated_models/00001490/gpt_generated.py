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
        # Create a large cylinder with diameter > height
        # Diameter = 20mm, Height = 10mm
        cylinder = cq.Workplane("XY").cylinder(10, 10)  # height, radius
    
        # Add a small circular cutout through the center
        # The hole should extend the full height of the cylinder
        result = cylinder.faces(">Z").workplane().hole(4)  # hole diameter = 4mm
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00001490/gpt_generated.stl')
