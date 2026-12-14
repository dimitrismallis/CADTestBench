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
        semi_diam = 40.0
        r = semi_diam / 2.0
    
        rect_w = 40.0
        rect_h = 60.0
        thickness = 6.0
    
        hole_d = semi_diam / 4.0
    
        # Coordinate system:
        # Bottom rounded end is a semicircle centered at (0, 0) spanning from x=-r..+r at y=0.
        # Rectangle sits above, from y=r up to y=r+rect_h.
        # If rect_w differs from 2r, keep straight sides at +/- rect_w/2 and blend into arc endpoints at +/-r.
        # To keep it "rectangle + semicircle" without steps, set rect_w == 2r.
        rect_w = 2.0 * r
    
        xL, xR = -rect_w / 2.0, rect_w / 2.0
        y0 = r               # bottom of rectangle (tangent to circle at y=r)
        yT = r + rect_h      # top of rectangle
    
        # Build a single closed outer wire: rectangle top + verticals + semicircle
        outer = (
            cq.Workplane("XY")
            .moveTo(xL, yT)           # start at top-left
            .lineTo(xR, yT)           # top edge
            .lineTo(xR, y0)           # right edge down to tangency point
            # semicircle from (r, y0) to (-r, y0) with center at (0,0)
            .radiusArc((xL, y0), r)   # 180° arc (large arc) due to geometry
            .close()
        )
    
        tag = outer.extrude(thickness)
    
        # Cut hole at center of semicircle: (0,0), through all
        tag = tag.faces(">Z").workplane(centerOption="ProjectedOrigin").center(0, 0).hole(hole_d)
    
        return tag
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00031303/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00031303/gpt_generated.step')
