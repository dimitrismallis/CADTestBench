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
        length = 200.0   # very long
        width = 40.0     # moderate width
        height = 10.0    # slight extrusion
    
        # Cutout dimensions (~1/4 the length)
        cutout_length = length / 4   # 50mm
        cutout_width = width / 2     # half the width
        cutout_height = height       # full height (through cut)
    
        # Create the main long rectangular box
        main_box = cq.Workplane("XY").box(length, width, height, centered=(True, True, False))
    
        # The cutout is positioned towards the bottom-right:
        # "right" in X direction: center at (length/2 - cutout_length/2, ...)
        # "bottom" in Y direction: center at (..., -width/2 + cutout_width/2, ...)
        cutout_x = length / 2 - cutout_length / 2   # right side
        cutout_y = -width / 2 + cutout_width / 2    # bottom side
    
        cutout = (
            cq.Workplane("XY")
            .box(cutout_length, cutout_width, cutout_height, centered=(True, True, False))
            .translate((cutout_x, cutout_y, 0))
        )
    
        # Subtract the cutout from the main box
        result = main_box.cut(cutout)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00997068/gpt_generated.stl')
