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
        # Parameters for the main prism
        length = 100.0
        width = 20.0
        height = 20.0
    
        # Parameters for the cutout
        cut_length = length / 4
        cut_width = width
        cut_height = height * 0.75
    
        # Main prism, centered at (0,0,0)
        main = cq.Workplane("XY").box(length, width, height)
    
        # The cutout box: position it so its right face aligns with the main box's right face,
        # and its bottom face aligns with the main box's bottom face.
        # Main box center: (0,0,0), so right face at x = +length/2, bottom at z = -height/2
        # Cutout center x: right face - cut_length/2
        cutout_center_x = (length / 2) - (cut_length / 2)
        cutout_center_z = (-height / 2) + (cut_height / 2)
        cutout = (
            cq.Workplane("XY")
            .transformed(offset=(cutout_center_x, 0, cutout_center_z))
            .box(cut_length, cut_width, cut_height)
        )
    
        # Subtract the cutout from the main box
        result = main.cut(cutout)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00031637/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00031637/gpt_generated.step')
