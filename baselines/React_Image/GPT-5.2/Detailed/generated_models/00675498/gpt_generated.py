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
        # --- Parameters (treat "units" as mm) ---
        rect_len = 0.75
        rect_wid = 0.664347
    
        trap_h = 0.374227
        trap_base_short = 0.280836
        trap_base_long = 0.562673
    
        extrude_depth = 0.664347
    
        # Build a single closed outer profile (rectangle + trapezoid) as one polyline.
        # Rectangle: from x=0..rect_len, y=-rect_wid/2..+rect_wid/2
        yb = -rect_wid / 2.0
        yt = rect_wid / 2.0
    
        # Trapezoid attached on rectangle right side (x=rect_len):
        # Its left vertical side has length trap_base_long, centered on y=0
        t_ybL = -trap_base_long / 2.0
        t_ytL = trap_base_long / 2.0
        # Right vertical side has length trap_base_short, centered on y=0 at x=rect_len+trap_h
        t_ybR = -trap_base_short / 2.0
        t_ytR = trap_base_short / 2.0
    
        xL = rect_len
        xR = rect_len + trap_h
    
        # Walk CCW around the combined outline.
        # Note: this assumes the trapezoid's long base fits within the rectangle height (it does here).
        pts = [
            (0.0, yb),      # rectangle bottom-left
            (xL, yb),       # rectangle bottom-right (before trapezoid)
            (xL, t_ybL),    # down/up along attach edge to trapezoid bottom-left
            (xR, t_ybR),    # trapezoid bottom-right
            (xR, t_ytR),    # trapezoid top-right
            (xL, t_ytL),    # trapezoid top-left
            (xL, yt),       # along attach edge to rectangle top-right
            (0.0, yt),      # rectangle top-left
        ]
    
        result = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(extrude_depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00675498/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00675498/gpt_generated.step')
