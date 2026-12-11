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
        W = 90.0                 # rectangle width
        H = W * 2.0 / 3.0        # rectangle height (~2/3 width)
        cut_side = W / 3.0       # square cutout (~1/3 of rectangle)
        thickness = 12.0         # extrusion thickness
    
        top_y = H / 2.0
        cut_center_y = top_y - cut_side / 2.0  # square's top edge at rectangle's top edge
    
        # Base solid
        base = cq.Workplane("XY").rect(W, H).extrude(thickness)
    
        # Cut square pocket/through-cut from the top face, downward through entire thickness
        result = (
            base.faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .center(0, cut_center_y)
            .rect(cut_side, cut_side)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00681999/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00681999/gpt_generated.step')
