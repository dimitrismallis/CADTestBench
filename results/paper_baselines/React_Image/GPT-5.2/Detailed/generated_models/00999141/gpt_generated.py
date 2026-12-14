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
        bottom_len = 0.628103
        top_len = 0.240157
        height = 0.722001
        top_shift_right = 0.009237   # top edge center relative to bottom center
        thickness = 0.011084
        final_shift_left = 0.018474  # translate final solid left
    
        # --- Compute trapezium corner coordinates (in XY) ---
        # Bottom edge centered at x=0, y=0
        x_bl = -bottom_len / 2.0
        x_br =  bottom_len / 2.0
        y_b = 0.0
    
        # Top edge centered at x=top_shift_right, y=height
        x_tl = top_shift_right - top_len / 2.0
        x_tr = top_shift_right + top_len / 2.0
        y_t = height
    
        # Points in CCW order
        pts = [(x_bl, y_b), (x_br, y_b), (x_tr, y_t), (x_tl, y_t)]
    
        # --- Build and extrude ---
        plate = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(thickness)
            .translate((-final_shift_left, 0, 0))
        )
    
        return plate
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00999141/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00999141/gpt_generated.step')
