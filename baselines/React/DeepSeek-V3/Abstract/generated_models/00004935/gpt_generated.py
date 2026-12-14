import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create base circle (diameter 20mm) and extrude 5mm
        # Then create smaller circle (diameter 15mm) on top and extrude 10mm
        result = (
            cq.Workplane("XY")
            .circle(10)  # Radius 10mm (diameter 20mm)
            .extrude(5)  # Extrude 5mm height
            .faces(">Z")  # Select top face
            .workplane()  # Create new workplane on top
            .circle(7.5)  # Radius 7.5mm (diameter 15mm)
            .extrude(10)  # Extrude 10mm height
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00004935/gpt_generated.stl')
