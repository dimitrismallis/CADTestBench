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
        length = 1.5
        width = 0.40625
        height = 0.023438
        hole_diameter = 0.046875
    
        # Define padding values
        side_padding = 0.048699
        width_padding = 0.039062
        left_padding = 0.242188
        right_padding = 0.242228
    
        # Create base rectangle
        part = cq.Workplane("XY").box(length, width, height)
    
        # Calculate hole positions more precisely
        # First hole - centered width-wise near left end
        hole1_x = -length/2 + left_padding
        hole1_y = 0
    
        # Second and third holes - symmetric near right end
        # Calculate exact y positions using width padding
        hole_spacing = width - 2 * (width_padding + hole_diameter/2)
        hole2_x = length/2 - right_padding
        hole2_y = hole_spacing/2
    
        hole3_x = length/2 - right_padding
        hole3_y = -hole_spacing/2
    
        # Add holes
        part = (
            part.faces(">Z").workplane()
            .pushPoints([(hole1_x, hole1_y), (hole2_x, hole2_y), (hole3_x, hole3_y)])
            .hole(hole_diameter)
        )
    
        # Move part up by half height to align base with origin
        part = part.translate((0, 0, height/2))
    
        return part
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00996473/gpt_generated.stl')
