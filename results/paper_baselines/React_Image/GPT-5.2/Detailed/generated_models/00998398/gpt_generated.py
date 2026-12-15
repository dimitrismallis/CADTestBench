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
        # --- Parameters (given) ---
        extrude_len   = 0.75
        mid_length    = 0.234841
        bottom_length = 0.11742
        mid_height    = 0.280088  # provided but not used in the point definitions as specified
        top_height    = 0.204477
        bottom_height = 0.279461
        mid_shift     = 0.004644
        bottom_shift  = 0.002349
    
        # --- Pentagon points (as specified) ---
        p_top = (0.0, top_height)
        p_mid_left = (-mid_length / 2.0 + mid_shift, 0.0)
        p_bot_left = (-bottom_length / 2.0 + bottom_shift, -bottom_height)
        p_bot_right = (bottom_length / 2.0 + bottom_shift, -bottom_height)
        p_mid_right = (mid_length / 2.0 + mid_shift, 0.0)
    
        pts = [p_top, p_mid_left, p_bot_left, p_bot_right, p_mid_right]
    
        # --- Create prism ---
        result = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(extrude_len)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00998398/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00998398/gpt_generated.step')
