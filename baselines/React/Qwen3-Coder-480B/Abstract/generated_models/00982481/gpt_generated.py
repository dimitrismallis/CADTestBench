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
        # Create a cylinder with radius 10 and height 30
        cylinder = cq.Workplane("XY").circle(10).extrude(30)
    
        # Create a workplane near the top of the cylinder (at height 25)
        # Place a larger circle (radius 15) and extrude it
        result = cylinder.faces(">Z").workplane(offset=-5).circle(15).extrude(10)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00982481/gpt_generated.stl')
