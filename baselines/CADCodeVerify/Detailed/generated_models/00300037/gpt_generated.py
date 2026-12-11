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
        # Dimensions
        u_length = 0.75
        u_width = 0.199115
        u_thickness = 0.165929
    
        # U cutout dimensions (to make a U shape)
        leg_width = 0.126106
        cutout_width = u_length - 2 * leg_width
        cutout_height = u_width * 0.6  # 60% of the U's height
    
        # Square dimensions
        sq_w = 0.126106
        sq_h = 0.225664
        sq_thickness = u_thickness
    
        # Create the U-shape profile by subtracting the cutout from the rectangle
        u_profile = (
            cq.Workplane("XY")
            .rect(u_length, u_width)
            .rect(cutout_width, cutout_height, centered=(True, False))
            .translate((0, -(u_width - cutout_height)/2, 0))  # Move cutout to bottom
        )
    
        # Extrude the U-shape (the cutout will be a hole)
        u_solid = (
            cq.Workplane("XY")
            .rect(u_length, u_width)
            .rect(cutout_width, cutout_height, centered=(True, False))
            .translate((0, -(u_width - cutout_height)/2, 0))
            .extrude(u_thickness)
        )
    
        # Calculate square positions (overlapping bottom left and right corners)
        overlap = 0.02
    
        left_sq_center = (
            -u_length/2 + sq_w/2 - overlap,
            -u_width/2 + sq_h/2 - overlap,
            0
        )
        right_sq_center = (
            u_length/2 - sq_w/2 + overlap,
            -u_width/2 + sq_h/2 - overlap,
            0
        )
    
        left_sq = (
            cq.Workplane("XY")
            .center(*left_sq_center[:2])
            .rect(sq_w, sq_h)
            .extrude(sq_thickness)
        )
    
        right_sq = (
            cq.Workplane("XY")
            .center(*right_sq_center[:2])
            .rect(sq_w, sq_h)
            .extrude(sq_thickness)
        )
    
        # Union all parts
        result = u_solid.union(left_sq).union(right_sq)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00300037/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00300037/gpt_generated.step')
