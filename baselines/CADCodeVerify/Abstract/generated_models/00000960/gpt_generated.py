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
        main_w = 40
        main_h = 20
        main_t = 2
    
        small_w = 16
        small_h = 10
        small_t = 2
    
        # Main rectangle (box)
        main = cq.Workplane("XY").box(main_w, main_h, main_t, centered=(True, True, False))
    
        # Calculate position for the small rectangle:
        # - Its left edge at main's right edge: x = main_w/2 + small_w/2
        # - Its bottom at halfway up main: y = (small_h/2) + (0.5*main_h - small_h/2) = 0.5*main_h
        # So center y = 0.5*main_h
        small_center_x = main_w/2 + small_w/2
        small_center_y = 0.5 * main_h
    
        small = (
            cq.Workplane("XY")
            .transformed(offset=(small_center_x, small_center_y, 0))
            .box(small_w, small_h, small_t, centered=(True, True, False))
        )
    
        # Combine both
        result = main.union(small)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00000960/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00000960/gpt_generated.step')
