import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create base rectangle (100mm long, 20mm wide, 5mm thick)
        result = cq.Workplane("XY").rect(100, 20).extrude(5)
    
        # Add three holes in triangular pattern on top face
        result = (
            result.faces(">Z").workplane()
            .pushPoints([(30, 0), (0, 8), (0, -8)])  # Triangle points
            .hole(4)  # 4mm diameter holes
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00996473/gpt_generated.stl')
