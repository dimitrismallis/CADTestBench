import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create base rectangle
        base_width = 0.153061
        base = cq.Workplane("XY").box(1.5, base_width, 0.918367)
    
        # Create top tier with same width as base
        result = (
            base
            .faces(">Z")  # Select top face
            .workplane()  # Create workplane on top face
            .rect(1.43878, base_width)  # Draw smaller rectangle (same width as base)
            .extrude(0.229592)  # Extrude upwards
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00997852/gpt_generated.stl')
