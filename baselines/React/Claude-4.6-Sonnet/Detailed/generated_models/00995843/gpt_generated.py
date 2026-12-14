import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Large cylinder: diameter 0.567213, height 0.5625
        large_radius = 0.567213 / 2
    
        # Small cylinder: diameter 0.266022, height 0.1875
        small_radius = 0.266022 / 2
    
        result = (
            cq.Workplane("XY")
            .circle(large_radius)
            .extrude(0.5625)
            .faces(">Z")
            .workplane()
            .circle(small_radius)
            .extrude(0.1875)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00995843/gpt_generated.stl')
