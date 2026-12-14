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
        # Main rectangle parameters
        main_length = 0.75
        main_width = 0.75
        main_height = 0.00195
    
        # Small rectangle parameters
        small_length = 0.281257
        small_width = 0.0625
        small_height = main_height  # same height
    
        # Main rectangle, centered at origin
        main = cq.Workplane("XY").box(main_length, main_width, main_height, centered=True)
    
        # Calculate position for the small rectangle:
        # - Its left edge flush with right edge of main rectangle: x = main_length/2 + small_length/2
        # - Its bottom edge at y = main_width/2 * 0 (origin) + main_width/2 * 1 (top) = halfway up: y = (main_width/2) - (small_width/2)
        small_x = (main_length / 2) + (small_length / 2)
        small_y = (main_width / 2) - (small_width / 2)
        small_z = 0  # same Z as main
    
        small = (
            cq.Workplane("XY")
            .transformed(offset=(small_x, small_y, 0))
            .box(small_length, small_width, small_height, centered=True)
        )
    
        # Union the two solids
        result = main.union(small)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00000960/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00000960/gpt_generated.step')
