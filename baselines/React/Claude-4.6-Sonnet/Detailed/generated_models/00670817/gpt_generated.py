import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        outer_diameter = 1.5
        height = 0.113636
        hole_diameter = 0.738636
    
        # Create cylinder by drawing a circle and extruding it
        result = (
            cq.Workplane("XY")
            .circle(outer_diameter / 2)
            .extrude(height)
            .faces(">Z")
            .workplane()
            .hole(hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00670817/gpt_generated.stl')
