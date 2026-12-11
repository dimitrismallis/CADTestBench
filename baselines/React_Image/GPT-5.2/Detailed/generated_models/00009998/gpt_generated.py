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
        L = 0.333333   # rectangle length (X)
        W = 0.066667   # rectangle width  (Y)
        H_rect = 0.083333
    
        r_cyl = 0.022222
        H_cyl = 0.666667
    
        # Place cylinder close to one long-side edge on the top face
        edge_clearance = 0.002  # small gap from the outer edge
        y_center = (W / 2) - r_cyl - edge_clearance
        x_center = 0.0  # centered along the length; only shifted toward one side edge
    
        base = cq.Workplane("XY").box(L, W, H_rect, centered=True)
    
        result = (
            base
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(x_center, y_center)
            .circle(r_cyl)
            .extrude(H_cyl, combine=True)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00009998/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00009998/gpt_generated.step')
