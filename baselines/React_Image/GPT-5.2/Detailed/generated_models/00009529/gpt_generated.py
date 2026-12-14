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
        # --- Given dimensions (units are mm by default in CadQuery, but here are abstract "units") ---
        rect_L = 1.5
        rect_W = 0.55102
        rect_H = 0.08347
    
        right_sq_side = 0.438776
        right_sq_H = 0.280162
    
        left_sq_side = 0.331633
        left_sq_H = 0.127551
    
        # --- Enforce stated constraints ---
        # Left square surface area should be 75% smaller than right => A_left = 0.25 * A_right
        desired_left_side = right_sq_side * 0.5  # since side scales with sqrt(area)
        if not math.isclose(left_sq_side, desired_left_side, rel_tol=1e-6, abs_tol=1e-9):
            left_sq_side = desired_left_side
    
        # Right square extruded by twice the amount of left
        desired_right_H = 2.0 * left_sq_H
        if not math.isclose(right_sq_H, desired_right_H, rel_tol=1e-6, abs_tol=1e-9):
            right_sq_H = desired_right_H
    
        # --- Build geometry ---
        # Base rectangle centered at origin, extruded up from Z=0 for easier placement of add-ons
        base = (
            cq.Workplane("XY")
            .rect(rect_L, rect_W, centered=True)
            .extrude(rect_H)
        )
    
        # Positions so squares touch (connect to) rectangle edges:
        # Rectangle extends from x = -rect_L/2 to +rect_L/2
        # Place each square so its inner face is flush with the corresponding rectangle edge.
        x_right = (rect_L / 2.0) + (right_sq_side / 2.0)
        x_left  = -(rect_L / 2.0) - (left_sq_side / 2.0)
    
        right_sq = (
            cq.Workplane("XY")
            .center(x_right, 0)
            .rect(right_sq_side, right_sq_side, centered=True)
            .extrude(right_sq_H)
        )
    
        left_sq = (
            cq.Workplane("XY")
            .center(x_left, 0)
            .rect(left_sq_side, left_sq_side, centered=True)
            .extrude(left_sq_H)
        )
    
        result = base.union(right_sq).union(left_sq)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00009529/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00009529/gpt_generated.step')
