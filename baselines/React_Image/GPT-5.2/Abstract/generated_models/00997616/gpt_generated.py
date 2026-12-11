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
        rect_w = 80.0          # longer edge length (X direction)
        rect_h = 40.0          # rectangle height (Y direction)
        tri_h  = 25.0          # height of isosceles triangle on top
        corner_cut = 10.0      # size of triangular cutouts at bottom corners
        thickness = 3.0        # extrusion thickness (Z)
    
        # Sanity: ensure cuts don't overlap
        corner_cut = min(corner_cut, rect_w/2 - 0.1, rect_h - 0.1)
    
        # Define key points (2D, on XY plane)
        xL, xR = -rect_w/2, rect_w/2
        yB, yT = -rect_h/2, rect_h/2
    
        # Pentagon with bottom corner cutouts:
        # Start at bottom edge after left cut, go CCW.
        pts = [
            (xL + corner_cut, yB),            # bottom edge (after left cut)
            (xR - corner_cut, yB),            # bottom edge (before right cut)
            (xR, yB + corner_cut),            # right cut diagonal endpoint
            (xR, yT),                         # right top of rectangle
            (0.0, yT + tri_h),                # triangle apex (isosceles)
            (xL, yT),                         # left top of rectangle
            (xL, yB + corner_cut),            # left cut diagonal endpoint
        ]
    
        plate = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(thickness)
        )
    
        return plate
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00997616/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00997616/gpt_generated.step')
