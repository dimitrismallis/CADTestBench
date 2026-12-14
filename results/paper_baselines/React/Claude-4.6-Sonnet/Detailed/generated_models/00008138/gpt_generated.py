import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        height = 0.75
        outer_radius = 0.07812 / 2
        inner_radius = 0.046741 / 2
    
        # Create hollow cylinder: outer cylinder minus inner cylinder
        result = (
            cq.Workplane("XY")
            .cylinder(height, outer_radius)
            .faces(">Z")
            .workplane()
            .circle(inner_radius)
            .cutThruAll()
            .translate((0, 0, height / 2))
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00008138/gpt_generated.stl')
