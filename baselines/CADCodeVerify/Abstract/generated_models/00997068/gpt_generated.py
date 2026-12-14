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
        main_length = 100.0
        main_width = 10.0
        main_height = 5.0
    
        cutout_length = main_length / 4.0  # 25 mm
        cutout_width = 4.0
        cutout_height = main_height + 1.0  # ensure it cuts through
    
        # Create the main long rectangle
        result = (
            cq.Workplane("XY")
            .rect(main_length, main_width)
            .extrude(main_height)
        )
    
        # Position for cutout: bottom right (positive X, negative Y)
        cutout_x = (main_length / 2) - (cutout_length / 2) - 2  # 2mm margin from right edge
        cutout_y = -(main_width / 2) + (cutout_width / 2) + 1   # 1mm margin from bottom edge
    
        # Create the cutout and subtract
        cutout = (
            cq.Workplane("XY")
            .center(cutout_x, cutout_y)
            .rect(cutout_length, cutout_width)
            .extrude(cutout_height)
        )
    
        final_result = result.cut(cutout)
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00997068/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00997068/gpt_generated.step')
