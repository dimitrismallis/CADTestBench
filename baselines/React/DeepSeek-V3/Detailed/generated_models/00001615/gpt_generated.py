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
        cylinder_height = 1.5
        cylinder_radius = 0.3  # diameter = 0.6
        cut_length = 0.235
        cut_width = 0.6  # exactly matching cylinder diameter
        cut_depth = 0.292
    
        # Create the main cylinder
        cylinder = cq.Workplane("XY").cylinder(cylinder_height, cylinder_radius)
    
        # Create the rectangular cutout positioned precisely at top center
        cutout = (
            cq.Workplane("XY")
            .box(cut_length, cut_width, cut_depth, centered=(True, True, False))
            .translate((0, 0, cylinder_height))  # position exactly at top
        )
    
        # Subtract the cutout from the cylinder
        result = cylinder.cut(cutout)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00001615/gpt_generated.stl')
