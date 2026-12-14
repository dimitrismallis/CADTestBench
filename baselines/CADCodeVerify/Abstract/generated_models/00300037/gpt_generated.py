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
        # --- Parameters ---
        u_outer_width = 40
        u_outer_height = 30
        u_thickness = 8
        u_leg_length = 22
        u_height = 15  # extrusion height
    
        square_size = 12
        square_overlap = 4  # how much the square overlaps the U's corner
    
        # --- U-shaped Sketch ---
        # The U is a rectangle with a rectangular cutout
        s = (
            cq.Sketch()
            .rect(u_outer_width, u_outer_height)
            .rect(u_outer_width - 2 * u_thickness, u_outer_height - u_leg_length, mode="s")
        )
    
        u_body = cq.Workplane("XY").placeSketch(s).extrude(u_height)
    
        # --- Squares at bottom left and right ---
        # Bottom edge of U is at y = -u_outer_height/2
        # Left edge at x = -u_outer_width/2, right at x = +u_outer_width/2
    
        # Left square center:
        left_x = -u_outer_width/2 + square_size/2 - square_overlap
        left_y = -u_outer_height/2 + square_size/2 - square_overlap
    
        # Right square center:
        right_x = u_outer_width/2 - square_size/2 + square_overlap
        right_y = -u_outer_height/2 + square_size/2 - square_overlap
    
        squares = (
            cq.Workplane("XY")
            .center(left_x, left_y)
            .rect(square_size, square_size)
            .center(right_x - left_x, right_y - left_y)
            .rect(square_size, square_size)
            .extrude(u_height)
        )
    
        # --- Union all parts ---
        result = u_body.union(squares)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00300037/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00300037/gpt_generated.step')
