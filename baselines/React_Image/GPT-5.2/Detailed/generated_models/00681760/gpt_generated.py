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
        # --- Parameters (units as given) ---
        L = 0.525     # rectangle length
        W = 0.75      # extrusion distance (rectangle "width")
        H = 0.1125    # rectangle height and trapezium height (cross-section height)
    
        trap_long = L
        trap_short = 0.3
        trap_h = H
    
        rect_y_max = H / 2.0
    
        long_half = trap_long / 2.0
        short_half = trap_short / 2.0
    
        # Trapezium with short base attached to the rectangle's top long edge (y = +H/2)
        trap_pts = [
            (-short_half, rect_y_max),
            ( short_half, rect_y_max),
            ( long_half,  rect_y_max + trap_h),
            (-long_half,  rect_y_max + trap_h),
        ]
    
        sk = (
            cq.Sketch()
            .rect(L, H)          # base rectangle cross-section
            .polygon(trap_pts)   # trapezium cross-section
        )
    
        # Extrude along +Z by W, then translate by -W/2 to center the solid about Z=0
        result = cq.Workplane("XY").placeSketch(sk).extrude(W).translate((0, 0, -W / 2.0))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00681760/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00681760/gpt_generated.step')
