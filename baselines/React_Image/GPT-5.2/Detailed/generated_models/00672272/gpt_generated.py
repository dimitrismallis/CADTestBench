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
        L = 0.647727
        W = 0.051136
        H = 0.025568
    
        sq_len = L / 16.0              # ~0.040483
        sq_wid = W                     # same as rectangle width
        sq_h = H / 3.0                 # ~0.008523
    
        # --- Base solid: long rectangular prism (centered) ---
        base = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Two small squares on the top face, centered on the short edges ---
        # Place their centers at x = ±(L/2 - sq_len/2), y = 0, sitting on top face.
        x_off = (L / 2.0) - (sq_len / 2.0)
    
        tabs = (
            cq.Workplane("XY")
            .pushPoints([(x_off, 0.0), (-x_off, 0.0)])
            .rect(sq_len, sq_wid)
            .extrude(sq_h, combine=False)
            .translate((0, 0, H / 2.0))  # move so tab bottoms sit on base top face
        )
    
        result = base.union(tabs)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00672272/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00672272/gpt_generated.step')
