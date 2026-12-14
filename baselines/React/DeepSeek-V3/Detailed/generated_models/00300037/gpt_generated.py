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
        u_length = 0.75
        u_width = 0.199115
        u_height = 0.165929
        square_size_x = 0.126106
        square_size_y = 0.225664
        overlap = 0.01  # Small overlap amount
        u_thickness = 0.05  # Thickness of U-shape legs
    
        # Create U-shape from three rectangles
        # Left leg
        left_leg = (
            cq.Workplane("XY")
            .moveTo(-u_length/2, -u_width/2)
            .rect(u_thickness, u_width)
            .extrude(u_height)
        )
    
        # Right leg
        right_leg = (
            cq.Workplane("XY")
            .moveTo(u_length/2 - u_thickness, -u_width/2)
            .rect(u_thickness, u_width)
            .extrude(u_height)
        )
    
        # Top connector
        top_connector = (
            cq.Workplane("XY")
            .moveTo(0, u_width/2 - u_thickness)
            .rect(u_length - 2*u_thickness, u_thickness)
            .extrude(u_height)
        )
    
        # Combine to form U-shape
        u_shape = left_leg.union(right_leg).union(top_connector)
    
        # Create left square
        left_square = (
            cq.Workplane("XY")
            .moveTo(-u_length/2 + overlap, -u_width/2 + overlap)
            .rect(square_size_x, square_size_y)
            .extrude(u_height)
        )
    
        # Create right square
        right_square = (
            cq.Workplane("XY")
            .moveTo(u_length/2 - square_size_x - overlap, -u_width/2 + overlap)
            .rect(square_size_x, square_size_y)
            .extrude(u_height)
        )
    
        # Combine all parts
        final_result = u_shape.union(left_square).union(right_square)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00300037/gpt_generated.stl')
