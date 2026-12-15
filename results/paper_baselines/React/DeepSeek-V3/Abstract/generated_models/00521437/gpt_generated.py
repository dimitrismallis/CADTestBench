import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create base rectangle (100x5) and extrude 5mm
        base = cq.Workplane("XY").rect(100, 5).extrude(5)
    
        # Create two rectangular holes positioned symmetrically
        result = (
            base.faces(">Z").workplane()  # Workplane on top face
            .pushPoints([(-20, 0), (20, 0)])  # Two points along X-axis
            .rect(40, 2)  # Create rectangle at each point
            .cutThruAll()  # Cut through the base
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00521437/gpt_generated.stl')
