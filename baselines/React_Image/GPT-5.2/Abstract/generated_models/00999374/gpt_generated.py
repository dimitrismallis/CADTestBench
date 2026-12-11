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
        bucket_thk = 18.0  # extrusion height of rhombus "bucket"
        arm_len = 60.0     # how far the arm sticks out
        arm_w = 22.0       # arm width (along bucket Z)
        arm_h = 14.0       # arm height (in the side-face plane)
    
        # Irregular 4-sided profile in XY (an "irregular rhombus"/diamond-like quad)
        pts = [(-35, 0), (-5, 22), (38, 6), (8, -28)]
    
        # --- Bucket solid ---
        bucket = (
            cq.Workplane("XY")
            .polyline(pts).close()
            .extrude(bucket_thk)
            .edges("|Z").fillet(2.0)  # soften vertical edges
        )
    
        # --- Arm: attach prism centered on one extruded side face ---
        model = (
            bucket
            .faces(">X")
            .workplane(centerOption="CenterOfMass")
            .rect(arm_h, arm_w, centered=True)
            .extrude(arm_len, combine=True)
        )
    
        # Fillet only the outer end of the arm (robust selection)
        model = model.faces(">X").edges().fillet(1.5)
    
        return model
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00999374/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00999374/gpt_generated.step')
