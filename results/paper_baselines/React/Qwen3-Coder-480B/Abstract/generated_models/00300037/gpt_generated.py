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
        # Define parameters
        u_width = 50
        u_depth = 30
        u_height = 40
        u_thickness = 10
    
        # Create U-shaped profile by drawing the outline
        u_profile = (
            cq.Workplane("XY")
            .moveTo(-u_width/2, -u_depth/2)  # Start at bottom left
            .lineTo(u_width/2, -u_depth/2)   # Bottom edge
            .lineTo(u_width/2, u_depth/2)    # Right edge
            .lineTo(u_width/2 - u_thickness, u_depth/2)  # Move inward
            .lineTo(u_width/2 - u_thickness, -u_depth/2 + u_thickness)  # Up along right side
            .lineTo(-u_width/2 + u_thickness, -u_depth/2 + u_thickness)  # Across top of U
            .lineTo(-u_width/2 + u_thickness, u_depth/2)  # Down left side
            .lineTo(-u_width/2, u_depth/2)   # Outer left edge
            .close()  # Back to start
        )
    
        # Extrude the U-shape
        u_solid = u_profile.extrude(u_height)
    
        # Create squares for bottom corners
        square_size = 15
    
        # Position squares at bottom corners (slightly overlapping)
        # Bottom left square
        left_square_x = -u_width/2 + square_size/2 - 2  # Overlap by 2mm
        left_square_y = -u_depth/2 + square_size/2 - 2  # Overlap by 2mm
    
        # Bottom right square
        right_square_x = u_width/2 - square_size/2 + 2  # Overlap by 2mm
        right_square_y = -u_depth/2 + square_size/2 - 2  # Overlap by 2mm
    
        # Create and extrude left square
        left_square = cq.Workplane("XY").rect(square_size, square_size).translate((left_square_x, left_square_y, 0))
        left_solid = left_square.extrude(u_height)
    
        # Create and extrude right square
        right_square = cq.Workplane("XY").rect(square_size, square_size).translate((right_square_x, right_square_y, 0))
        right_solid = right_square.extrude(u_height)
    
        # Combine all parts
        result = u_solid.union(left_solid).union(right_solid)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00300037/gpt_generated.stl')
