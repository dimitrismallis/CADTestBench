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
        # Create a square base (10x10x1 mm)
        square = cq.Workplane("XY").box(10, 10, 1)
    
        # Cut a tiny rectangle hole in the center
        result = square.faces(">Z").workplane().rect(2, 1).cutBlind(-1)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00037161/gpt_generated.stl')
