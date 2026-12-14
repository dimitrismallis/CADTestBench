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
        rect_length = 0.333333
        rect_width = 0.066667
        rect_height = 0.083333
    
        cyl_radius = 0.022222
        cyl_height = 0.666667
    
        # Create the rectangle (box), centered at origin
        base = cq.Workplane("XY").box(rect_length, rect_width, rect_height, centered=True)
    
        # Calculate cylinder center position:
        # Place it on the +X edge, centered in Y, on top face (Z = +rect_height/2)
        cyl_x = (rect_length / 2) - cyl_radius  # very close to +X edge
        cyl_y = 0  # centered in Y
        cyl_z = rect_height / 2  # base of cylinder sits on top face
    
        # Create the cylinder and union it to the base
        cyl = (
            cq.Workplane("XY")
            .center(cyl_x, cyl_y)
            .workplane(offset=cyl_z)
            .circle(cyl_radius)
            .extrude(cyl_height)
        )
    
        result = base.union(cyl)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00009998/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00009998/gpt_generated.step')
