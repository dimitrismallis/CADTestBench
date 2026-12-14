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
        width = 60.0       # width of the square
        height = 60.0      # height of the square
        corner_radius = 10.0  # radius for rounded corners
        extrude_depth = 20.0  # extrusion depth
    
        # Create a rounded square by drawing a rectangle and filleting the corners
        result = (
            cq.Workplane("XY")
            .rect(width, height)
            .extrude(extrude_depth)
            .edges("|Z")
            .fillet(corner_radius)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00521969/gpt_generated.stl')
