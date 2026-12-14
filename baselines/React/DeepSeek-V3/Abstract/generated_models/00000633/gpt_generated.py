import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create a rectangular plate
        plate = cq.Workplane("XY").box(50, 30, 5)  # 50mm x 30mm x 5mm
    
        # Add a centered circular hole with explicit construction geometry
        plate = (plate.faces(">Z").workplane()
                 .rect(40, 20, forConstruction=True)  # Construction rectangle
                 .center(0, 0)  # Ensure center position
                 .hole(10))  # 10mm diameter hole
    
        return plate
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00000633/gpt_generated.stl')
