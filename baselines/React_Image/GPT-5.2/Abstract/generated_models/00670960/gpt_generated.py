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
        rect_L = 60.0          # rectangle length (X)
        rect_W = 54.0          # rectangle width  (Y), slightly shorter and close to rect_L
        thickness = 2.0        # thin plate
    
        # Trapezium proportions
        base_len = (2.0 / 3.0) * rect_W
        base_angle_deg = 45.0
        side_len = 0.10 * base_len     # "slim" angular sides
    
        # Slight right shift from the center of the short edge
        x_shift = 0.06 * rect_L
    
        # --- Derived trapezium geometry ---
        alpha = math.radians(base_angle_deg)
        inset = side_len * math.cos(alpha)   # horizontal inset per side from base to top
        trap_h = side_len * math.sin(alpha)  # trapezium height
        top_len = max(0.5, base_len - 2.0 * inset)
    
        # Attach to rectangle +Y edge (y = rect_W/2), trapezium extends to +Y
        y0 = rect_W / 2.0
    
        # Points for trapezium (closed polyline), in XY plane
        trap_pts = [
            (x_shift - base_len / 2.0, y0),
            (x_shift + base_len / 2.0, y0),
            (x_shift + top_len / 2.0,  y0 + trap_h),
            (x_shift - top_len / 2.0,  y0 + trap_h),
        ]
    
        # --- Build 2D wires then combine into a single face ---
        wp = cq.Workplane("XY")
    
        profile = (
            wp
            .rect(rect_L, rect_W)
            .polyline(trap_pts).close()  # adds a second wire on same workplane
            .combine()                   # combines overlapping wires into final wire set
        )
    
        # Extrude the resulting face
        result = profile.extrude(thickness)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00670960/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00670960/gpt_generated.step')
