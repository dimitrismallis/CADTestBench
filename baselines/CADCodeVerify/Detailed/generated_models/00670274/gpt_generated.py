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
        # Dimensions
        length = 0.333015
        width = 0.908225
        height = 0.006055
        cutout_size = 0.090822
    
        # Main rectangle (centered at origin)
        main = cq.Workplane("XY").box(length, width, height, centered=True)
    
        # Calculate corner positions (relative to center)
        x_off = (length / 2) - (cutout_size / 2)
        y_off = (width / 2) - (cutout_size / 2)
        corner_centers = [
            ( x_off,  y_off),
            (-x_off,  y_off),
            (-x_off, -y_off),
            ( x_off, -y_off),
        ]
    
        # Create cutouts at each corner
        cutouts = (
            cq.Workplane("XY")
            .pushPoints(corner_centers)
            .box(cutout_size, cutout_size, height, centered=True)
        )
    
        # Subtract cutouts from main body
        result = main.cut(cutouts)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00670274/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00670274/gpt_generated.step')
