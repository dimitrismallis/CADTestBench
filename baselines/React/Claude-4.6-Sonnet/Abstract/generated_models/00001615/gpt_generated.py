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
        radius = 20       # mm
        height = 80       # mm
        diameter = radius * 2  # 40mm
    
        # Cut parameters: 1/4 of height and 1/4 of diameter
        cut_height = height / 4      # 20mm
        cut_width = diameter / 4     # 10mm (1/4 of diameter)
        cut_depth = diameter         # full depth to cut through
    
        # Create the base cylinder centered at origin
        cylinder = cq.Workplane("XY").cylinder(height, radius)
    
        # Create a cutting box positioned at the top of the cylinder
        # The cut removes 1/4 of the height from the top
        # and 1/4 of the diameter from one side
        # Box is positioned so it cuts from the top-right portion
        cut_box = (
            cq.Workplane("XY")
            .box(cut_width, cut_depth, cut_height, centered=False)
            .translate((0, -cut_depth / 2, height / 2 - cut_height))
        )
    
        # Subtract the cut box from the cylinder
        result = cylinder.cut(cut_box)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00001615/gpt_generated.stl')
