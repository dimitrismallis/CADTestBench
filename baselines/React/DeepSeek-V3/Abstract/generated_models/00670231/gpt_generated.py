import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create a rectangular base (50x30mm) and extrude it to 10mm height
        result = cq.Workplane("XY").rect(50, 30).extrude(10)
    
        # Add a hole offset 15mm to the left of center (x=-15, y=0) with 10mm diameter
        result = result.faces(">Z").workplane().pushPoints([(-15, 0)]).hole(10)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00670231/gpt_generated.stl')
