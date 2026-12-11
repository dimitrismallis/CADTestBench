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
        # Parameters (units as provided)
        L = 1.05964
        W = 0.56859
        H = 0.26362
    
        cut_L = L / 4.0
        cut_W = W
        cut_H = 3.0 * H / 4.0
    
        # Main rectangular prism, centered at origin
        main = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # Cut-out prism: same width, shorter length, reduced height
        # Position it on the right side of the main box:
        # main right face at x = +L/2, so cut center x is +L/2 - cut_L/2
        cut = (
            cq.Workplane("XY")
            .box(cut_L, cut_W, cut_H, centered=True)
            .translate((L/2.0 - cut_L/2.0, 0, 0))
        )
    
        result = main.cut(cut)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00031637/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00031637/gpt_generated.step')
