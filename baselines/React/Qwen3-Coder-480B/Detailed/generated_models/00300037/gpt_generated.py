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
        u_length = 0.75
        u_width = 0.199115
        u_thickness = 0.165929
    
        square_width = 0.126106
        square_height = 0.225664
    
        # Create U-shaped profile using a polyline
        # Define points for the U shape
        half_length = u_length / 2
        half_width = u_width / 2
        wall_thickness = 0.05  # Thickness of U walls
    
        # Create U profile as a wire
        u_profile = (
            cq.Workplane("XY")
            .moveTo(-half_length, -half_width)  # Bottom left
            .lineTo(-half_length, half_width)   # Left side up
            .lineTo(half_length, half_width)    # Top side
            .lineTo(half_length, -half_width)   # Right side down
            .lineTo(half_length - wall_thickness, -half_width)  # Inward
            .lineTo(half_length - wall_thickness, half_width - wall_thickness)  # Up
            .lineTo(-half_length + wall_thickness, half_width - wall_thickness)  # Across
            .lineTo(-half_length + wall_thickness, -half_width)  # Down
            .close()
        )
    
        # Extrude the U shape
        u_solid = u_profile.extrude(u_thickness)
    
        # Create left square at bottom left corner
        # Position it to slightly overlap with the U's bottom left corner
        left_square_x = -half_length + square_width/2 - 0.01  # Slightly overlapping
        left_square_y = -half_width + square_height/2
    
        left_square = (
            cq.Workplane("XY")
            .center(left_square_x, left_square_y)
            .rect(square_width, square_height)
            .extrude(u_thickness)
        )
    
        # Create right square at bottom right corner
        # Position it to slightly overlap with the U's bottom right corner
        right_square_x = half_length - square_width/2 + 0.01  # Slightly overlapping
        right_square_y = -half_width + square_height/2
    
        right_square = (
            cq.Workplane("XY")
            .center(right_square_x, right_square_y)
            .rect(square_width, square_height)
            .extrude(u_thickness)
        )
    
        # Combine all parts
        result = u_solid.union(left_square).union(right_square)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00300037/gpt_generated.stl')
