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
        # ---- Parameters (units as given) ----
        d1 = 1.5
        h1 = 0.06
    
        d2 = 0.75
        h2 = 0.375
    
        rect_len_x = 0.21   # length along X
        rect_w_y   = 0.45   # width along Y
    
        pad_from_outer = 0.12  # padding from edge of first cylinder (outer radius)
    
        r1 = d1 / 2.0
    
        # Rectangle placement:
        # Ensure rectangle's +X edge is (r1 - pad_from_outer) from center.
        rect_center_x = (r1 - pad_from_outer) - rect_len_x / 2.0
        rect_center_y = 0.0
    
        # ---- Model ----
        base = cq.Workplane("XY").circle(d1 / 2.0).extrude(h1)
    
        boss = (
            base.faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .circle(d2 / 2.0)
            .extrude(h2)  # adds on top of base
        )
    
        # Cut rectangle from the base cylinder only (through base thickness).
        result = (
            boss.faces(">Z[-2]")  # the top face of the base (under the boss)
            .workplane(centerOption="CenterOfMass")
            .center(rect_center_x, rect_center_y)
            .rect(rect_len_x, rect_w_y)
            .cutBlind(-h1)  # cut downward through base thickness
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00520671/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00520671/gpt_generated.step')
