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
        # --- Parameters ---
        d = 30.0
        r = d / 2.0
        h = 2.0 * d  # height is twice its diameter
    
        # --- Base cylinder as a Solid (most robust) ---
        cyl_solid = cq.Solid.makeCylinder(r, h)
    
        base = cq.Workplane("XY").newObject([cyl_solid])
    
        # --- Angled cutting tool ---
        L = 10.0 * d
        angle_deg = 35.0
    
        tool = (
            cq.Workplane("XY")
            .box(L, L, L, centered=True)
            .rotate((0, 0, 0), (0, 1, 0), angle_deg)
            # offset so the cut removes roughly one-third
            .translate((0.6 * r, 0.0, h / 2.0))
        )
    
        result = base.cut(tool)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00036518/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00036518/gpt_generated.step')
