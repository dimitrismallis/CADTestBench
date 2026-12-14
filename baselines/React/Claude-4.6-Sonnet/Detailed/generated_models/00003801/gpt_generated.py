import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        height = 0.09494
        outer_diameter = 1.5
        hole_diameter = 0.93038
    
        # Create the outer cylinder
        result = (
            cq.Workplane("XY")
            .cylinder(height, outer_diameter / 2)
            .faces(">Z")
            .workplane()
            .hole(hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00003801/gpt_generated.stl')
