import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        rect_length = 80.0
        rect_width  = 40.0
        rect_height = 20.0
    
        # Cylinder diameter = 1/4 of rectangle length
        cyl_diameter = rect_length / 4.0   # 20mm
        cyl_radius   = cyl_diameter / 2.0  # 10mm
        cyl_height   = 30.0                # height of the cylinder
    
        # Step 1: Create the rectangular block
        result = (
            cq.Workplane("XY")
            .rect(rect_length, rect_width)
            .extrude(rect_height)
        )
    
        # Step 2: Draw a circle at the center of the top face and extrude upward
        result = (
            result
            .faces(">Z")
            .workplane()
            .circle(cyl_radius)
            .extrude(cyl_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00681754/gpt_generated.stl')
