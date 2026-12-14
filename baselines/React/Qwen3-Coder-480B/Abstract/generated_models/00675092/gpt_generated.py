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
        # Create a right triangle using the fluent API and extrude it
        result = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(10, 0)
            .lineTo(0, 5)
            .close()
            .extrude(1.0)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00675092/gpt_generated.stl')
