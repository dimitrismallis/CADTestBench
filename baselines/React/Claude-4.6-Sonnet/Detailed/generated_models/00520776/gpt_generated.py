import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Outer cylinder
        result = (
            cq.Workplane("XY")
            .circle(1.5 / 2)          # outer radius = 0.75
            .extrude(0.381001)         # positive extrusion to form cylinder
            .faces(">Z")
            .workplane()
            .circle(0.060198 / 2)     # inner hole radius = 0.030099
            .cutThruAll()              # negative extrusion through entire cylinder
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00520776/gpt_generated.stl')
