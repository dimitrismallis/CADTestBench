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
        rect_L = 80.0   # long side (X)
        rect_W = 40.0   # short side (Y) ~ half of rect_L
    
        # Right trapezoid attached to +X end of rectangle
        trap_len = 35.0          # extension in +X (distance between bases)
        trap_base_long = rect_W  # long base length (shares rectangle end edge)
        trap_base_short = 22.0   # short base length (parallel to long base)
    
        thickness = 20.0
    
        # Rectangle extents (centered at origin)
        x0 = -rect_L / 2.0
        x1 =  rect_L / 2.0
        y0 = -rect_W / 2.0
        y1 =  rect_W / 2.0
    
        # Trapezoid short base centered about y=0 at x = x1 + trap_len
        ys0 = -trap_base_short / 2.0
        ys1 =  trap_base_short / 2.0
        xr = x1 + trap_len
    
        # Single closed outline (CCW) of rectangle + attached right trapezoid:
        # bottom-left -> bottom-right -> (trapezoid short base bottom) -> (trapezoid short base top)
        # -> top-right -> top-left -> close
        pts = [
            (x0, y0),   # rectangle bottom-left
            (x1, y0),   # rectangle bottom-right (trapezoid long base bottom)
            (xr, ys0),  # trapezoid short base bottom
            (xr, ys1),  # trapezoid short base top
            (x1, y1),   # rectangle top-right (trapezoid long base top)
            (x0, y1),   # rectangle top-left
        ]
    
        profile = (
            cq.Workplane("XY")
            .moveTo(*pts[0])
            .polyline(pts[1:])
            .close()
        )
    
        result = profile.extrude(thickness)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00675498/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00675498/gpt_generated.step')
