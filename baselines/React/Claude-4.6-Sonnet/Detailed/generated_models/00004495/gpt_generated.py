import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Dimensions
        height = 0.75
        outer_diameter = 0.85714
        inner_diameter = 0.535714
    
        outer_radius = outer_diameter / 2
        inner_radius = inner_diameter / 2
    
        # Create hollow cylinder: outer cylinder minus inner hole
        result = (
            cq.Workplane("XY")
            .cylinder(height, outer_radius)
            .faces(">Z")
            .workplane()
            .circle(inner_radius)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00004495/gpt_generated.stl')
