import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create a rectangular prism centered at the origin
        # length=0.75, width=0.0075, height=0.075
        result = cq.Workplane("XY").box(0.75, 0.0075, 0.075)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00008315/gpt_generated.stl')
