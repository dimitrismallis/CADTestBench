import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create base rectangle and extrude
        base = (cq.Workplane("XY")
                .rect(1.5, 0.75)
                .extrude(0.034954))
    
        # Calculate positions for the columns (symmetrical placement)
        x_offset = (1.5/2) - (0.35911/2) - 0.055864
        y_offset = (0.75/2) - (0.581568/2)
    
        # Create columns at both ends, extruding downward
        columns = (base.faces(">Z").workplane()
                   .transformed(offset=(-x_offset, 0, 0))
                   .rect(0.35911, 0.581568)
                   .extrude(-0.699153)  # Negative for downward extrusion
                   .faces(">Z").workplane()
                   .transformed(offset=(2*x_offset, 0, 0))
                   .rect(0.35911, 0.581568)
                   .extrude(-0.699153))  # Negative for downward extrusion
    
        return columns
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00997677/gpt_generated.stl')
