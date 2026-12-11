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
        cylinder_height = 1.5
        cylinder_diameter = 0.6
        cylinder_radius = cylinder_diameter / 2
    
        # Cut parameters
        cut_length = 0.235  # About 1/4 of diameter
        cut_width = cylinder_diameter  # Equal to diameter
        cut_height = 0.292  # About 1/5 of height
    
        # Create the cylinder
        cylinder = cq.Workplane("XY").cylinder(cylinder_height, cylinder_radius)
    
        # Create the cut box
        # Position it at the top center of the cylinder, extending downward
        # The cylinder is centered, so its top is at Z = cylinder_height/2
        # The cut box should be positioned so its top aligns with the cylinder's top
        cut_box = (
            cq.Workplane("XY")
            .box(cut_length, cut_width, cut_height)
            .translate((0, 0, cylinder_height/2 - cut_height/2))
        )
    
        # Cut the box from the cylinder
        result = cylinder.cut(cut_box)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00001615/gpt_generated.stl')
