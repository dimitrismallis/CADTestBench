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
        # Dimensions (units as provided)
        main_L = 0.75
        main_W = 0.75
        H = 0.00195
    
        tab_L = 0.281257
        tab_W = 0.0625
    
        # Main rectangle (thin plate), centered at origin
        main = cq.Workplane("XY").box(main_L, main_W, H, centered=True)
    
        # Second rectangle positioned:
        # - left edge flush to main's right edge: x = +main_L/2
        # - bottom edge starts halfway up main in Y: y = 0
        tab_center_x = (main_L / 2) + (tab_L / 2)
        tab_center_y = (tab_W / 2)  # makes tab's bottom edge at y=0
        tab = (
            cq.Workplane("XY")
            .center(tab_center_x, tab_center_y)
            .box(tab_L, tab_W, H, centered=True)
        )
    
        result = main.union(tab)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00000960/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00000960/gpt_generated.step')
