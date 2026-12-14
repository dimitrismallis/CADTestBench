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
        rect_w = 30.0
        rect_l = 3.0 * rect_w     # length ~3x width
        rect_h = 10.0
    
        # Right square is the "larger" one
        sqR_side = 20.0
        sqR_h = 12.0
    
        # Left square has 75% smaller area than right => 25% of area
        # side scales by sqrt(0.25)=0.5
        sqL_side = sqR_side * 0.5
        sqL_h = sqR_h * 0.5        # larger square extruded twice the smaller
    
        # --- Base rectangle prism ---
        base = cq.Workplane("XY").box(rect_l, rect_w, rect_h, centered=True)
    
        # --- Add squares on left and right edges, connected to rectangle ---
        # Place them so their inner faces coincide with the rectangle end faces:
        # rectangle extends from x = -rect_l/2 to +rect_l/2
        # square prism centered at x = end +/- side/2 so it touches/attaches.
        right_sq = (
            cq.Workplane("XY")
            .box(sqR_side, sqR_side, sqR_h, centered=True)
            .translate((rect_l/2 + sqR_side/2, 0, 0))
        )
    
        left_sq = (
            cq.Workplane("XY")
            .box(sqL_side, sqL_side, sqL_h, centered=True)
            .translate((-rect_l/2 - sqL_side/2, 0, 0))
        )
    
        result = base.union(right_sq).union(left_sq)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00009529/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00009529/gpt_generated.step')
