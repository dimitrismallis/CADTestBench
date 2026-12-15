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
        L = 120.0  # length (X) - long
        W = 30.0   # width  (Y)
        H = 20.0   # height (Z)
    
        cut_L = L / 4.0
        cut_W = W
        cut_H = 3.0 * H / 4.0
    
        # --- Base solid ---
        base = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Cutout block ---
        # Place cut so its right face is flush with the base right face (>X),
        # and centered in Y; centered in Z so it doesn't fully remove the height.
        cutout = (
            cq.Workplane("XY")
            .box(cut_L, cut_W, cut_H, centered=True)
            .translate((L/2.0 - cut_L/2.0, 0, 0))
        )
    
        result = base.cut(cutout)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00031637/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00031637/gpt_generated.step')
