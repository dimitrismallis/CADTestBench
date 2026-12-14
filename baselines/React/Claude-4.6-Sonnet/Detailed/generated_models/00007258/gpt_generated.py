import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create a rectangular prism with specified dimensions, centered at origin
        # length = 0.19091, width = 0.01705, height = 0.75
        result = cq.Workplane("XY").box(0.19091, 0.01705, 0.75, centered=True)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00007258/gpt_generated.stl')
