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
        base_w = 80.0
        base_h = 20.0
    
        step2_w = 55.0
        step2_h = 18.0
    
        step3_w = 30.0
        step3_h = 16.0
    
        depth = 60.0  # extrusion depth (into +Z)
    
        # Derived total height
        total_h = base_h + step2_h + step3_h
    
        # We will draw the side profile in the XY plane:
        # X = width of steps, Y = height of pedestal
        # Bottom of pedestal at y=0, centered about x=0
        x0 = -base_w / 2.0
        x1 = -step2_w / 2.0
        x2 = -step3_w / 2.0
    
        X0 = base_w / 2.0
        X1 = step2_w / 2.0
        X2 = step3_w / 2.0
    
        y0 = 0.0
        y1 = base_h
        y2 = base_h + step2_h
        y3 = total_h
    
        # Outline (counter-clockwise) of the stepped profile
        pts = [
            (x0, y0),
            (X0, y0),
            (X0, y1),
            (X1, y1),
            (X1, y2),
            (X2, y2),
            (X2, y3),
            (x2, y3),
            (x2, y2),
            (x1, y2),
            (x1, y1),
            (x0, y1),
        ]
    
        profile = (
            cq.Workplane("XY")
            .moveTo(*pts[0])
            .polyline(pts[1:])
            .close()
        )
    
        # Extrude into 3D
        result = profile.extrude(depth)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00682075/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00682075/gpt_generated.step')
