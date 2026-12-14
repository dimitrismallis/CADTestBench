import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create the base rectangular prism
        result = cq.Workplane("XY").box(1.5, 1.02857, 0.17143)
    
        # Add four holes on top face near each corner
        result = (
            result.faces(">Z").workplane()  # Select top face
            .rect(1.5 - 2*0.263507, 1.02857 - 2*0.219429, forConstruction=True)  # Construction rectangle for hole positions
            .vertices()  # Select all four vertices of the construction rectangle
            .hole(0.095635)  # Create holes at each vertex
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00006578/gpt_generated.stl')
