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
        # Main plate dimensions
        main_length = 1.5
        main_width = 0.413793
        main_height = 0.031034
    
        # Calculate cutout dimensions
        cutout_length = (main_length - 1.28276) / 2
        cutout_width = main_width - 0.31034
    
        # Create main plate
        plate = cq.Workplane("XY").rect(main_length, main_width).extrude(main_height)
    
        # Create first cutout (left side)
        cutout1 = (
            cq.Workplane("XY")
            .rect(cutout_length, cutout_width)
            .extrude(main_height, combine=False)
            .translate((-main_length/2 + cutout_length/2, 0, 0))
            .edges("|Z and >X").fillet(0.025)  # Now fillet on 3D solid
        )
    
        # Create second cutout (right side)
        cutout2 = (
            cq.Workplane("XY")
            .rect(cutout_length, cutout_width)
            .extrude(main_height, combine=False)
            .translate((main_length/2 - cutout_length/2, 0, 0))
            .edges("|Z and <X").fillet(0.025)  # Now fillet on 3D solid
        )
    
        # Subtract cutouts from main plate
        result = plate.cut(cutout1).cut(cutout2)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00998088/gpt_generated.stl')
