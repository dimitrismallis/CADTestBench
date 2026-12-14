import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create base rectangle (100x60mm) with 5mm extrusion
        result = cq.Workplane("XY").rect(100, 60).extrude(5)
    
        # Create cut-out (40x20mm) positioned at midpoint of length and slightly above height midpoint
        result = (result
            .faces(">Z")  # Select top face
            .workplane()  # Create workplane on top face
            .center(0, 10)  # Offset 10mm in Y (slightly above midpoint)
            .rect(40, 20)  # Create cut-out rectangle
            .cutThruAll()  # Cut all the way through
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00002298/gpt_generated.stl')
