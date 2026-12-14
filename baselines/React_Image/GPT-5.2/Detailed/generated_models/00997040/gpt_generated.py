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
        # --- Parameters (CadQuery default units; treat "units" as mm-equivalent) ---
        rect_len = 0.75
        rect_w   = 0.042
        rect_h   = 0.0018  # thin height
    
        sq1 = 0.021        # first square side
        sq2 = 0.0192       # second square side
    
        depth = 0.84       # 20 * 0.042
    
        # Coordinate system: XY sketch, extrude +Z.
        # Base rectangle spans x in [0, rect_len], y in [0, rect_h]
        # First square:
        #   bottom-right at (rect_len, rect_h)
        #   bottom-left on x = rect_len/2 vertical line
        # -> so it spans x in [rect_len - sq1, rect_len], y in [rect_h, rect_h + sq1]
        x_sq1_l = rect_len - sq1
        x_sq1_r = rect_len
        y_sq1_b = rect_h
        y_sq1_t = rect_h + sq1
    
        # Second square:
        # bottom-right aligns with top-right of first square => (x_sq1_r, y_sq1_t)
        # -> spans x in [x_sq1_r - sq2, x_sq1_r], y in [y_sq1_t, y_sq1_t + sq2]
        x_sq2_l = x_sq1_r - sq2
        x_sq2_r = x_sq1_r
        y_sq2_b = y_sq1_t
        y_sq2_t = y_sq1_t + sq2
    
        # Build a single closed outline (counter-clockwise)
        pts = [
            (0.0, 0.0),           # bottom-left of base
            (rect_len, 0.0),      # bottom-right of base
            (rect_len, rect_h),   # top-right of base (also bottom-right of sq1)
            (rect_len, y_sq2_t),  # up along right edge to top of sq2
            (x_sq2_l, y_sq2_t),   # left along top of sq2
            (x_sq2_l, y_sq2_b),   # down to bottom of sq2 (top of sq1)
            (x_sq1_l, y_sq2_b),   # left to sq1's left edge at y=y_sq1_t
            (x_sq1_l, y_sq1_b),   # down to bottom of sq1 (top of base)
            (0.0, rect_h),        # left along top of base to x=0
        ]
    
        profile = (
            cq.Workplane("XY")
            .moveTo(*pts[0])
            .lineTo(*pts[1])
            .lineTo(*pts[2])
            .lineTo(*pts[3])
            .lineTo(*pts[4])
            .lineTo(*pts[5])
            .lineTo(*pts[6])
            .lineTo(*pts[7])
            .lineTo(*pts[8])
            .close()
        )
    
        result = profile.extrude(depth)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00997040/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00997040/gpt_generated.step')
