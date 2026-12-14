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
        # Create a rectangle and extrude it
        result = cq.Workplane("XY").rect(50, 30).extrude(10)
    
        # Create a cylinder in the middle and cut it out
        result = result.faces(">Z").workplane().circle(10).cutThruAll()
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00521895/gpt_generated.stl')
