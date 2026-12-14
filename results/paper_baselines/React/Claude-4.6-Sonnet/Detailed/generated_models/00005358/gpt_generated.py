import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        height = 0.01463
        outer_diameter = 1.5
        inner_diameter = 1.45232
    
        outer_radius = outer_diameter / 2
        inner_radius = inner_diameter / 2
    
        # Create the ring by extruding an annular profile
        ring = (
            cq.Workplane("XY")
            .circle(outer_radius)
            .circle(inner_radius)
            .extrude(height)
        )
    
        return ring
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00005358/gpt_generated.stl')
