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
        plate_len = 80.0
        plate_wid = 50.0
        plate_thk = 8.0
    
        tube_outer_d = 24.0
        tube_inner_d = 14.0
        tube_h = 20.0
    
        # --- Model ---
        base = cq.Workplane("XY").rect(plate_len, plate_wid).extrude(plate_thk)
    
        # Create a hollow cylinder (tube) centered on the plate and fused to it
        result = (
            base.faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .circle(tube_outer_d / 2.0)
            .circle(tube_inner_d / 2.0)
            .extrude(tube_h)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00521895/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00521895/gpt_generated.step')
