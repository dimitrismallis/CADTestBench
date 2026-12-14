import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Tall, very long, and very narrow rectangular prism
        # length (X) = 200mm (very long)
        # width (Y) = 10mm (very narrow)
        # height (Z) = 80mm (tall)
        result = cq.Workplane("XY").box(200, 10, 80)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00008315/gpt_generated.stl')
