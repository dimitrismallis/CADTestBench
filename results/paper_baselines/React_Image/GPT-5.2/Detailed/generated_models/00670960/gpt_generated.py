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
        L = 0.75
        W = 0.605769
        thickness = 0.018035
    
        # Trapezium parameters
        base_len = 0.375
        leg_len = 0.028846
        base_angle_deg = 45.0
    
        ang = math.radians(base_angle_deg)
        trap_h = leg_len * math.sin(ang)
        inset = leg_len * math.cos(ang)
        top_len = base_len - 2.0 * inset
        top_len = max(top_len, 1e-6)
    
        # Attach to +X short edge of rectangle; shift slightly +Y ("right")
        x_edge = L / 2.0
        y_shift = 0.03
        y0 = y_shift
    
        # Trapezoid vertices (CCW), bottom base coincident with rectangle +X edge
        p1 = (x_edge,          y0 - base_len / 2.0)  # bottom-left
        p2 = (x_edge,          y0 + base_len / 2.0)  # bottom-right
        p3 = (x_edge + trap_h, y0 + top_len / 2.0)   # top-right
        p4 = (x_edge + trap_h, y0 - top_len / 2.0)   # top-left
    
        rect_solid = cq.Workplane("XY").rect(L, W).extrude(thickness)
    
        trap_solid = (
            cq.Workplane("XY")
            .moveTo(*p1)
            .lineTo(*p2)
            .lineTo(*p3)
            .lineTo(*p4)
            .close()
            .extrude(thickness)
        )
    
        # Robust boolean union in 3D
        result = rect_solid.union(trap_solid)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00670960/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00670960/gpt_generated.step')
