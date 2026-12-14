import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # First cylinder: height=0.681818, diameter=0.681818 (radius=0.340909)
        cyl1_height = 0.681818
        cyl1_diameter = 0.681818
        cyl1_radius = cyl1_diameter / 2
    
        # Second cylinder: height=0.252273, diameter=1.5 (radius=0.75)
        cyl2_height = 0.252273
        cyl2_diameter = 1.5
        cyl2_radius = cyl2_diameter / 2
    
        # Create first cylinder
        part = cq.Workplane("XY").circle(cyl1_radius).extrude(cyl1_height)
    
        # Create second cylinder on top of the first
        part = (
            part
            .faces(">Z")
            .workplane()
            .circle(cyl2_radius)
            .extrude(cyl2_height)
        )
    
        return part
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00982481/gpt_generated.stl')
