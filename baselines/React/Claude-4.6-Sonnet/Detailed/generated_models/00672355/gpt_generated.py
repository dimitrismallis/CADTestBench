import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create the base cylinder: diameter 0.95, height 0.475
        cylinder = (
            cq.Workplane("XY")
            .circle(0.95 / 2)
            .extrude(0.475)
        )
    
        # On the top face, add a thin rectangle: width 0.76, length 0.7, extruded 0.2375
        result = (
            cylinder
            .faces(">Z")
            .workplane()
            .rect(0.76, 0.7)
            .extrude(0.2375)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00672355/gpt_generated.stl')
