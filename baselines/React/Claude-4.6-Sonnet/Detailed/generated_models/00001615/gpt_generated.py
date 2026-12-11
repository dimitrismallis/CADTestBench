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
        height = 1.5
        diameter = 0.6
        radius = diameter / 2  # 0.3
    
        # Cut dimensions
        cut_length = 0.235   # X direction
        cut_width = 0.6      # Y direction (full diameter)
        cut_height = 0.292   # Z direction (depth from top)
    
        # Create the cylinder centered at origin, extending from z=0 to z=height
        cylinder = cq.Workplane("XY").cylinder(height, radius)
        # cylinder is centered by default, so it goes from z=-0.75 to z=0.75
    
        # The top of the cylinder is at z = height/2 = 0.75
        # The cut starts at the top and goes downward by cut_height
        # So the cut box occupies z from (height/2 - cut_height) to (height/2)
        # Center of cut box in Z: height/2 - cut_height/2
    
        cut_z_center = height / 2 - cut_height / 2  # 0.75 - 0.146 = 0.604
    
        # Create the cutting box centered at (0, 0, cut_z_center)
        # The box is centered in X and Y
        cut_box = (
            cq.Workplane("XY")
            .center(0, 0)
            .workplane(offset=cut_z_center - cut_height / 2)
            .box(cut_length, cut_width, cut_height, centered=(True, True, False))
        )
    
        # Subtract the cut box from the cylinder
        result = cylinder.cut(cut_box)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00001615/gpt_generated.stl')
