import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create a rectangular base
        result = cq.Workplane("XY").box(50, 30, 5)
    
        # Add four holes near each corner
        result = (
            result.faces(">Z").workplane()  # Select top face
            .rect(40, 20, forConstruction=True)  # Create reference rectangle for hole positions
            .vertices()  # Select all four vertices
            .hole(3)  # Create 3mm diameter holes
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00006578/gpt_generated.stl')
