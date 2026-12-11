import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Main cylinder dimensions
        diameter = 50  # Larger than height
        height = 30
    
        # Create main cylinder with centered hole
        result = (
            cq.Workplane("XY")
            .cylinder(height, diameter/2)  # radius = diameter/2
            .faces(">Z")  # Select just the top face
            .workplane()  # Create workplane on top face
            .hole(10)  # Centered hole through entire height
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00001490/gpt_generated.stl')
