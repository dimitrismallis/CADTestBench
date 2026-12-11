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
        # --- Inputs in meters ---
        length_m = 0.06   # X
        width_m  = 0.06   # Y
        height_m = 0.75   # Z extrusion
        pad_m    = 0.0045 # wall thickness on each side
    
        # --- Convert to mm (CadQuery default units) ---
        L = length_m * 1000.0
        W = width_m  * 1000.0
        H = height_m * 1000.0
        t = pad_m    * 1000.0
    
        inner_L = L - 2.0 * t
        inner_W = W - 2.0 * t
        if inner_L <= 0 or inner_W <= 0:
            raise ValueError("Padding is too large; inner dimensions would be non-positive.")
    
        # Outer solid, then cut inner void thru all
        tube = (
            cq.Workplane("XY")
            .rect(L, W)
            .extrude(H)  # +Z
            .faces(">Z").workplane()
            .rect(inner_L, inner_W)
            .cutThruAll()
        )
    
        return tube
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00670259/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00670259/gpt_generated.step')
