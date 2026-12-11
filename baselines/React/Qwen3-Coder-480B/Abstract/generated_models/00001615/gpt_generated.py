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
        # Define cylinder parameters
        cylinder_height = 20
        cylinder_radius = 10
    
        # Create the main cylinder
        cylinder = cq.Workplane("XY").cylinder(cylinder_height, cylinder_radius)
    
        # Calculate dimensions for the cut (1/4 of cylinder dimensions)
        cut_length = cylinder_radius * 2 * 0.25  # 1/4 of diameter
        cut_width = cylinder_radius * 2 * 0.25   # 1/4 of diameter
        cut_height = cylinder_height * 0.25      # 1/4 of height
    
        # Create cut box and position it at the corner of the top face
        # Position it at the positive X, positive Y corner of the top face
        # The cylinder spans from -radius to +radius in X and Y directions
        # So the corner is at (radius, radius), and we need to adjust for the cut box size
        x_pos = cylinder_radius - cut_length/2
        y_pos = cylinder_radius - cut_width/2
        z_pos = cylinder_height - cut_height/2  # Center of cut in Z direction
    
        cut_box = (
            cq.Workplane("XY")
            .box(cut_length, cut_width, cut_height)
            .translate((x_pos, y_pos, z_pos))
        )
    
        # Cut the box from the cylinder
        result = cylinder.cut(cut_box)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00001615/gpt_generated.stl')
