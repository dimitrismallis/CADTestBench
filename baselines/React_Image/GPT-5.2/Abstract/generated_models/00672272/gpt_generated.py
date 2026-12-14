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
        L = 160.0     # main length
        W = 24.0      # main width
        T = 6.0       # main thickness (extrusion in Z)
    
        tab_len  = L / 16.0   # "1/16 length"
        tab_side = W          # "same width" and square => side = W
        tab_thk  = T / 3.0    # "1/3 the extrusion"
    
        # Two squares connected to the center of the short edge (stacked in Z)
        gap = 1.0
        z_off = (tab_side / 2.0) + (gap / 2.0)
    
        # --- Base long rectangular prism ---
        base = cq.Workplane("XY").box(L, W, T, centered=True)
    
        # --- Tabs as true square prisms extending from the +X short edge ---
        # Place so the tab touches the +X face of the base exactly:
        # base +X face at x = +L/2, tab is centered at x = L/2 + tab_len/2
        tab_solid = cq.Workplane("XY").box(tab_len, tab_side, tab_thk, centered=True)
    
        tab1 = tab_solid.translate((L / 2.0 + tab_len / 2.0, 0.0,  z_off))
        tab2 = tab_solid.translate((L / 2.0 + tab_len / 2.0, 0.0, -z_off))
    
        result = base.union(tab1).union(tab2)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00672272/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00672272/gpt_generated.step')
