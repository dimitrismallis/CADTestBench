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
        rect_length = 0.647727
        rect_width = 0.051136
        rect_height = 0.025568
    
        square_length = rect_length / 16  # ~0.040483
        square_width = rect_width
        square_height = rect_height / 3  # ~0.008523
    
        # Create the base rectangle
        base = (
            cq.Workplane("XY")
            .rect(rect_length, rect_width)
            .extrude(rect_height)
        )
    
        # Calculate square positions (centered on short edges)
        x_positions = [
            -rect_length/2 + square_length/2,
            rect_length/2 - square_length/2
        ]
    
        # Add both squares in one operation
        part = (
            base.faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .pushPoints([(x, 0) for x in x_positions])
            .rect(square_length, square_width)
            .extrude(square_height)
        )
    
        return part
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00672272/gpt_generated.stl')
