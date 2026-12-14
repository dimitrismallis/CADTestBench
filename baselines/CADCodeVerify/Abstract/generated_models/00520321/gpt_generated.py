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
        width = 20
        length = 2 * width
        height = 12
        cyl_d = width / 4
        cyl_h = height / 4
    
        # Base block
        block = cq.Workplane("XY").box(length, width, height, centered=True)
    
        # Cylinder positions: parallel to X, symmetric about Y=0, attached to bottom face
        cyl_y_offset = width / 4  # distance from center to place cylinders along Y
        cyl_z = -height / 2 - cyl_h / 2  # bottom of block, so cylinder sits just below
    
        # Create two cylinders
        cylinders = (
            cq.Workplane("XY")
            .center(-length/4, cyl_y_offset)
            .cylinder(cyl_h, cyl_d/2, centered=True)
            .center(length/2, -2*cyl_y_offset)  # move to other side
            .cylinder(cyl_h, cyl_d/2, centered=True)
            .translate((0, 0, cyl_z))
        )
    
        # Combine block and cylinders
        result = block.union(cylinders)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00520321/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00520321/gpt_generated.step')
