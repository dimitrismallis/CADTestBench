import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create a cylinder with radius 10mm and height 20mm
        cylinder = cq.Workplane("XY").cylinder(20, 10)
    
        # Add rectangular cutout in center with better proportions
        result = (
            cylinder
            .faces(">Z")  # Select top face
            .workplane(centerOption="CenterOfMass")  # Ensure centered workplane
            .rect(8, 4)   # Create more proportional rectangle (8mm x 4mm)
            .cutThruAll() # Cut through entire cylinder
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00039227/gpt_generated.stl')
