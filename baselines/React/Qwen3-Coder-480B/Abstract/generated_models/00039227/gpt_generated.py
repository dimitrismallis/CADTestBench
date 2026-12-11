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
        # Create a cylinder with radius 10 and height 20
        cylinder = cq.Workplane("XY").cylinder(20, 10)
    
        # Create a rectangular hole through the center
        result = cylinder.faces(">Z").workplane().rect(8, 4).cutThruAll()
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00039227/gpt_generated.stl')
