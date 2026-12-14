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
        # Main prism dimensions
        length = 1.05964
        width = 0.56859
        height = 0.26362
    
        # Cut-out dimensions
        cut_length = length / 4
        cut_width = width
        cut_height = height * 0.75
    
        # Main prism (centered at origin)
        main = cq.Workplane("XY").box(length, width, height)
    
        # Calculate the position for the cut-out:
        # The main box is centered at (0,0,0), so its max X is length/2
        # The cut-out should be flush with the right side (max X), bottom (min Z), and back (min Y)
        cutout_origin_x = (length / 2) - (cut_length / 2)
        cutout_origin_y = 0  # centered in Y, since width matches
        cutout_origin_z = -(height / 2) + (cut_height / 2)
    
        cutout = (
            cq.Workplane("XY")
            .transformed(offset=(cutout_origin_x, cutout_origin_y, cutout_origin_z))
            .box(cut_length, cut_width, cut_height)
        )
    
        # Subtract the cut-out from the main prism
        result = main.cut(cutout)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00031637/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00031637/gpt_generated.step')
