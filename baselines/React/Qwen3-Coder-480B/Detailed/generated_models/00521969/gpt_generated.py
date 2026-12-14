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
        # Define parameters
        length = 0.74999
        width = 0.73843
        height = 0.11078
        fillet_radius = 0.038
    
        # Create the rounded square and extrude
        result = (
            cq.Workplane("XY")
            .rect(length, width)
            .extrude(height)
            .edges()
            .fillet(fillet_radius)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00521969/gpt_generated.stl')
