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
        # Define dimensions
        rect_length = 40
        rect_width = 30
        rect_height = 10
        cylinder_diameter = rect_length / 4
        cylinder_height = 15
    
        # Create the rectangular block with fillets
        result = (
            cq.Workplane("XY")
            .rect(rect_length, rect_width)  # Sketch rectangle
            .extrude(rect_height)  # Extrude to create block
            .edges("|Z").fillet(2)  # Add fillets to vertical edges
            .faces(">Z")  # Select top face
            .workplane()  # Create new workplane on top face
            .circle(cylinder_diameter/2)  # Sketch circle (radius = diameter/2)
            .extrude(cylinder_height)  # Extrude circle to create cylinder
            .faces(">Z").edges().chamfer(1)  # Add chamfer to top edge of cylinder
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00681754/gpt_generated.stl')
