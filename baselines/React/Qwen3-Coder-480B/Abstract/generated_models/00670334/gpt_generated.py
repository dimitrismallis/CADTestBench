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
        # Create a rectangular sketch and extrude it
        result = cq.Workplane("XY").rect(20, 10).extrude(5)
    
        # Add a circular hole at the center
        result = result.faces(">Z").workplane().hole(3)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00670334/gpt_generated.stl')
