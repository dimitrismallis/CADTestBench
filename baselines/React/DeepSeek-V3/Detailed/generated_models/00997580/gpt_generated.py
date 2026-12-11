import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create base rectangular object
        base = (
            cq.Workplane("XY")
            .rect(1.125, 1.5)  # Length and width
            .extrude(0.06)     # Height
        )
    
        # Create slot on top face
        result = (
            base.faces(">Z")  # Select top face
            .workplane()      # Create workplane on top face
            .rect(0.3825, 0.7575)  # Slot dimensions
            .cutBlind(-0.03)  # Cut downward to create slot (negative extrude)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00997580/gpt_generated.stl')
