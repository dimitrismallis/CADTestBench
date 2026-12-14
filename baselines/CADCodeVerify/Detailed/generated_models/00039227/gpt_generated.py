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
        cyl_diameter = 1.27949
        cyl_radius = cyl_diameter / 2
        cyl_height = 1.5  # Arbitrary height, since not specified
    
        rect_length = 0.787604
        rect_width = 0.506095
        rect_height = cyl_height + 1  # Ensure it cuts through entire cylinder
    
        # Create the cylinder
        cyl = cq.Workplane("XY").cylinder(cyl_height, cyl_radius)
    
        # Create the rectangle (box) to cut out, centered on cylinder
        rect = (
            cq.Workplane("XY")
            .box(rect_length, rect_width, rect_height, centered=True)
        )
    
        # Subtract the rectangle from the cylinder
        result = cyl.cut(rect)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00039227/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00039227/gpt_generated.step')
