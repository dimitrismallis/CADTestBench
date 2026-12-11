import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Define dimensions
        length = 0.475652
        width1 = 0.049547
        width2 = 0.0198188  # Adjusted to be smaller than width1
        height = 0.317101
    
        # Create the base rectangle and extrude
        result = (
            cq.Workplane("XY")
            .rect(length, width1)  # First rectangle (wider)
            .extrude(height)
            .faces(">Z")  # Select top face
            .workplane()  # Create new workplane on top
            .rect(length, width2)  # Second rectangle (narrower)
            .extrude(height)  # Extrude same height
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00984833/gpt_generated.stl')
