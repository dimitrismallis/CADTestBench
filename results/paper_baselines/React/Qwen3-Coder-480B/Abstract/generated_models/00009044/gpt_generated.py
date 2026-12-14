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
        # Create a short cylinder with large diameter
        cylinder = cq.Workplane("XY").circle(25).extrude(5)  # 50mm diameter, 5mm height
    
        # Add a small circular cutout at the center
        result = cylinder.faces(">Z").workplane().hole(5)  # 5mm diameter hole
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00009044/gpt_generated.stl')
