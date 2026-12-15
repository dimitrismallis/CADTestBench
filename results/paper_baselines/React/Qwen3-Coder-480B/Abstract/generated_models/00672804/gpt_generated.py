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
        # Create a square base and extrude it slightly
        square = cq.Workplane("XY").rect(20, 20).extrude(2)
    
        # Create a small hole in the center
        result = square.faces(">Z").workplane().hole(3)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00672804/gpt_generated.stl')
