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
        # Define triangle vertices
        # Equilateral triangle centered at origin
        side = 40.0
        height = side * math.sqrt(3) / 2
    
        # Vertices of the equilateral triangle
        p1 = (0, height * 2 / 3)           # top vertex
        p2 = (-side / 2, -height / 3)      # bottom-left vertex
        p3 = (side / 2, -height / 3)       # bottom-right vertex
    
        extrude_height = 20.0
    
        result = (
            cq.Workplane("XY")
            .moveTo(p1[0], p1[1])
            .lineTo(p2[0], p2[1])
            .lineTo(p3[0], p3[1])
            .close()
            .extrude(extrude_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00001977/gpt_generated.stl')
