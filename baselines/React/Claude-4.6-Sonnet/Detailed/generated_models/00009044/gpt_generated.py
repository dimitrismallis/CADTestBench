import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create cylinder with height 0.375 and diameter 1.5 (radius 0.75)
        # Then add a circular cutout at center with diameter 0.237219
        result = (
            cq.Workplane("XY")
            .cylinder(0.375, 0.75)  # height=0.375, radius=0.75
            .faces(">Z")
            .workplane()
            .hole(0.237219)  # diameter=0.237219, through hole
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00009044/gpt_generated.stl')
