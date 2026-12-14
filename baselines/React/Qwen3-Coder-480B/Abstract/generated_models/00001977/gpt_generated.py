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
        # Create a triangle using the fluent API polygon method and extrude it
        result = (
            cq.Workplane("XY")
            .polygon(3, 10)  # Create equilateral triangle with diameter of 10mm
            .extrude(5)      # Extrude 5mm thick
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00001977/gpt_generated.stl')
