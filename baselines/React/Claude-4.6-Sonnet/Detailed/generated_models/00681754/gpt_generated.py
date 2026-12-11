import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        length = 1.09115
        width = 1.5
        height = 0.361568
        cyl_diameter = 0.427203
        cyl_radius = cyl_diameter / 2
        cyl_height = 0.271176
    
        # Create the rectangular block
        result = (
            cq.Workplane("XY")
            .rect(length, width)
            .extrude(height)
            # Select the top face and create a workplane
            .faces(">Z")
            .workplane()
            # Draw a circle at the center (0,0) of the top face
            .circle(cyl_radius)
            # Extrude the cylinder upward
            .extrude(cyl_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00681754/gpt_generated.stl')
