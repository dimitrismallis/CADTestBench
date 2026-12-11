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
        # Cylinder parameters
        cyl_height = 0.468766
        cyl_diameter = 1.31858
        cyl_radius = cyl_diameter / 2
    
        # Box parameters
        box_length = 1.5
        box_width = 0.1875
        box_height = 0.075
    
        # Create the cylinder, centered at origin
        cylinder = cq.Workplane("XY").cylinder(cyl_height, cyl_radius)
    
        # Calculate the Z position for the box so its bottom sits on top of the cylinder
        box_z = cyl_height / 2 + box_height / 2
    
        # Create the box, centered, and move it above the cylinder
        box = (
            cq.Workplane("XY")
            .box(box_length, box_width, box_height, centered=True)
            .translate((0, 0, box_z))
        )
    
        # Combine the cylinder and box
        result = cylinder.union(box)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00019015/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00019015/gpt_generated.step')
