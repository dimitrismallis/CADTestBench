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
        rect_len = 80.0
        rect_wid = 40.0
        rect_h   = 20.0
    
        cyl_d = rect_len / 4.0   # as requested: ~1/4 of rectangle length
        cyl_h = 25.0
    
        # --- Model ---
        base = (
            cq.Workplane("XY")
            .rect(rect_len, rect_wid)
            .extrude(rect_h)
        )
    
        result = (
            base
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(cyl_d / 2.0)
            .extrude(cyl_h)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00681754/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00681754/gpt_generated.step')
