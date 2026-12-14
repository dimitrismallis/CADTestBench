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
        vert_h = 80.0          # overall height of vertical leg
        vert_w = 18.0          # thickness (width) of vertical leg
        horiz_len = 28.0       # length of the horizontal foot (smaller than vertical)
        foot_h = 16.0          # thickness (height) of the foot section
        curve_bulge = 8.0      # how much the outer edge of vertical leg bows outward
        extrude_h = 20.0       # 3D thickness in Z
    
        # Coordinate system: build an L with its bottom-left at (0,0)
        # We'll make the *outer right edge* of the vertical leg slightly curved.
        #
        # Outline (counter-clockwise):
        # (0,0) -> (horiz_len,0) -> (horiz_len,foot_h) -> (vert_w,foot_h)
        # -> (vert_w, vert_h) -> arc to (vert_w, foot_h) with bulge outwards
        # BUT we need a single closed wire without self-overlap, so we build:
        # (0,0) -> (horiz_len,0) -> (horiz_len,foot_h) -> (vert_w,foot_h)
        # -> (vert_w,vert_h) -> (0,vert_h) -> (0,0)
        # and replace the straight outer edge (vert_w,foot_h)->(vert_w,vert_h) with an arc.
        #
        # We'll create the arc from top to bottom so we can define a 3-point arc
        # with a mid-point pushed out to the right by curve_bulge.
    
        x0, y0 = 0.0, 0.0
        xR = vert_w
        xF = horiz_len
        yF = foot_h
        yT = vert_h
    
        # Arc definition: from (xR, yT) down to (xR, yF) with a mid point bulging right
        arc_mid = (xR + curve_bulge, (yT + yF) / 2.0)
    
        profile = (
            cq.Workplane("XY")
            .moveTo(x0, y0)
            .lineTo(xF, y0)
            .lineTo(xF, yF)
            .lineTo(xR, yF)
            # curved outer edge of vertical leg: go to top via arc (bottom->top)
            .threePointArc(arc_mid, (xR, yT))
            .lineTo(x0, yT)
            .close()
        )
    
        result = profile.extrude(extrude_h)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00995733/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00995733/gpt_generated.step')
