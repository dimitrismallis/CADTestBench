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
        # --- Parameters (mm) ---
        R = 30.0          # circle radius
        H = 20.0          # extrusion height
    
        # Isosceles trapezium notch from the +Y (top) side
        cut_depth = 10.0
        top_width = 16.0
        bot_width = 8.0
    
        y_top = R
        y_bot = R - cut_depth
    
        # Trapezoid vertices (counter-clockwise), symmetric about X=0
        trap_pts = [
            (-top_width / 2, y_top),
            ( top_width / 2, y_top),
            ( bot_width / 2, y_bot),
            (-bot_width / 2, y_bot),
        ]
    
        sk = (
            cq.Sketch()
            .circle(R)                          # base circle region
            .polygon(trap_pts, mode="s")        # subtract trapezium region
        )
    
        result = cq.Workplane("XY").placeSketch(sk).extrude(H)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00681831/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00681831/gpt_generated.step')
