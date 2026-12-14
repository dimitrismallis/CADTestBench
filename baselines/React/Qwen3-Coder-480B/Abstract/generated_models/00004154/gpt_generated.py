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
        # Create a rectangle, extrude it, then fillet all edges to create a rounded rectangular prism
        # Rectangle dimensions: 20mm x 10mm, extruded by 5mm with 2mm fillet radius
        result = (
            cq.Workplane("XY")
            .rect(20, 10)
            .extrude(5)
            .edges()  # Select all edges
            .fillet(2)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00004154/gpt_generated.stl')
