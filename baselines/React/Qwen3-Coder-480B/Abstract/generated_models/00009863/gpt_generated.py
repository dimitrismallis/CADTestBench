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
        # Create a rectangular prism that is short, wide, and long
        # Dimensions: short (height) = 10mm, wide = 100mm, long = 200mm
        result = cq.Workplane("XY").box(200, 100, 10)  # length, width, height
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00009863/gpt_generated.stl')
