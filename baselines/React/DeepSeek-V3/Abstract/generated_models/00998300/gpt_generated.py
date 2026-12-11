import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create the vertical part of the T
        result = (
            cq.Workplane("XY")
            .rect(20, 100)  # 20mm wide, 100mm tall vertical rectangle
            .extrude(5)     # Extrude 5mm
            # Add horizontal part near top
            .faces(">Z")    # Select top face
            .workplane()    # Create new workplane on top
            .transformed(offset=(0, 40, 0))  # Move up 40mm from center (closer to top)
            .rect(25, 20)   # 25mm long (1/4 of 100), 20mm wide horizontal rectangle
            .extrude(5)     # Extrude same 5mm thickness
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00998300/gpt_generated.stl')
