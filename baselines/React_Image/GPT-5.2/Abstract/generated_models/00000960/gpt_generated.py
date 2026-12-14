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
        # Parameters
        base_w = 60.0
        base_h = 40.0
    
        small_w = 25.0
        small_h = 18.0
    
        thickness = 8.0
    
        # Placement logic:
        # Base rectangle is centered at origin, so:
        #   base right edge x = +base_w/2
        #   base mid-height y = 0  (halfway up from bottom to top)
        # Small rectangle should have:
        #   left edge at x = +base_w/2  -> center x = base_w/2 + small_w/2
        #   bottom edge at y = 0        -> center y = small_h/2
        small_cx = base_w / 2.0 + small_w / 2.0
        small_cy = small_h / 2.0
    
        profile = (
            cq.Workplane("XY")
            .rect(base_w, base_h)
            .center(small_cx, small_cy)
            .rect(small_w, small_h)
        )
    
        result = profile.extrude(thickness)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00000960/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00000960/gpt_generated.step')
