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
        # Create a rhombus using the fluent API
        # Define a rhombus with vertices at (0,20), (15,0), (0,-20), (-15,0)
        result = (
            cq.Workplane("XY")
            .moveTo(0, 20)
            .lineTo(15, 0)
            .lineTo(0, -20)
            .lineTo(-15, 0)
            .close()
            .extrude(10)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00038438/gpt_generated.stl')
