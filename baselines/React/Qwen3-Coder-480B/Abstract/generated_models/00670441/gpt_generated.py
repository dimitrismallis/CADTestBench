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
        # Create a regular octagon and extrude it
        # Using polygon with 8 sides and a diameter of 10mm
        # Then extrude by 5mm in the Z direction
        result = cq.Workplane("XY").polygon(8, 10).extrude(5)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00670441/gpt_generated.stl')
