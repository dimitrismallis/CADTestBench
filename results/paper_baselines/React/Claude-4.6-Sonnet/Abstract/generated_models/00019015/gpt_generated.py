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
        cyl_height = 20       # short cylinder
        cyl_diameter = 80     # large diameter
    
        rect_length = 90      # slightly longer than cylinder diameter (80)
        rect_width = 10       # narrow
        rect_height = 8       # short
    
        # Create the cylinder centered at origin (top face at z = cyl_height/2 = 10)
        cylinder = cq.Workplane("XY").cylinder(cyl_height, cyl_diameter / 2)
    
        # The top of the cylinder is at z = cyl_height / 2 = 10
        # The rectangular prism sits on top: its bottom at z=10, centered in XY
        # centered=(True, True, False) means centered in X and Y, but starts at z=10
        rect_z_bottom = cyl_height / 2
    
        rect_prism = (
            cq.Workplane("XY")
            .workplane(offset=rect_z_bottom)
            .box(rect_length, rect_width, rect_height, centered=(True, True, False))
        )
    
        # Combine both shapes
        result = cylinder.union(rect_prism)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00019015/gpt_generated.stl')
