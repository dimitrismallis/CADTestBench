import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create the base square (1.5 x 1.5 units)
        result = cq.Workplane("XY").rect(1.5, 1.5).extrude(0.023438)
    
        # Create the smaller centered square (1.3875 x 1.3875 units)
        result = result.faces(">Z").workplane().rect(1.3875, 1.3875).extrude(0.023438)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00676218/gpt_generated.stl')
