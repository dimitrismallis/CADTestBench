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
        outer_r = 20.0
        outer_h = 6.0
    
        inner_r = 10.0
        inner_h = 8.0
    
        # Notch parameters (cut into the outer cylinder)
        notch_w = 10.0   # X size
        notch_l = 14.0   # Y size
        notch_gap = 1.0
        notch_center_x = inner_r + notch_gap + notch_w / 2.0  # right of inner cylinder
    
        # --- Base cylinder ---
        base = cq.Workplane("XY").circle(outer_r).extrude(outer_h)
    
        # --- Cut rectangular notch from base (ensures it affects outer cylinder ring) ---
        base = (
            base
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(notch_center_x, 0)
            .rect(notch_w, notch_l)
            .cutBlind(-outer_h)   # cut through the base thickness
        )
    
        # --- Add inner cylinder in the middle and extrude it ---
        result = (
            base
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(inner_r)
            .extrude(inner_h)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00520671/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00520671/gpt_generated.step')
