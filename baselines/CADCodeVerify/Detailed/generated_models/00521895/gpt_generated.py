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
        length = 1.0
        width = 0.75
        height = 0.75
        cyl_outer_d = 0.5
        cyl_inner_d = 0.35  # Make the wall visible, adjust as needed
        cyl_height = height
    
        # Create the rectangular prism
        box = cq.Workplane("XY").box(length, width, height)
    
        # Create the hollow cylinder (tube)
        # Centered at (0,0), same as box
        outer_cyl = (
            cq.Workplane("XY")
            .circle(cyl_outer_d / 2)
            .extrude(cyl_height)
        )
        inner_cyl = (
            cq.Workplane("XY")
            .circle(cyl_inner_d / 2)
            .extrude(cyl_height)
        )
        tube = outer_cyl.cut(inner_cyl)
    
        # Subtract the tube from the box to create a hollow cylinder through the box
        result = box.cut(tube)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00521895/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00521895/gpt_generated.step')
