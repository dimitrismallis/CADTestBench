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
        # --- Irregular pentagon parameters (mm) ---
        # Define points CCW. The bottom edge is p0->p1 and is intentionally the shortest.
        p0 = (-8.0, 0.0)
        p1 = ( 8.0, 0.0)   # bottom edge length = 16 (shortest)
        p2 = (18.0, 18.0)
        p3 = ( 3.0, 42.0)
        p4 = (-16.0, 22.0)
    
        pts = [p0, p1, p2, p3, p4]
    
        # Approximate pentagon "height" as its Y-span
        ys = [p[1] for p in pts]
        pent_h = max(ys) - min(ys)  # here: 42 - 0 = 42 mm
    
        # Extrude almost 2x height (e.g., 1.9x)
        extrude_h = 1.9 * pent_h  # 79.8 mm
    
        # --- Build sketch and extrude ---
        result = (
            cq.Workplane("XY")
            .moveTo(*pts[0])
            .lineTo(*pts[1])
            .lineTo(*pts[2])
            .lineTo(*pts[3])
            .lineTo(*pts[4])
            .close()
            .extrude(extrude_h)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00998398/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00998398/gpt_generated.step')
