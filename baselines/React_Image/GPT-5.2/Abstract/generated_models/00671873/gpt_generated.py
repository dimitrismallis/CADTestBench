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
        base_len = 80.0     # overall width in X
        base_h   = 20.0     # base height in Z
    
        step_len = 45.0     # upper step width in X (centered)
        step_h   = 15.0     # upper step height in Z
    
        depth    = 50.0     # extrusion depth in Y
    
        # Half-dimensions
        bx = base_len / 2.0
        sx = step_len / 2.0
    
        z0 = 0.0
        z1 = base_h
        z2 = base_h + step_h
    
        # Create a single closed "stepped" profile in the XZ plane:
        # Starting at bottom-left, go clockwise around the outline.
        pts = [
            (-bx, z0),
            ( bx, z0),
            ( bx, z1),
            ( sx, z1),
            ( sx, z2),
            (-sx, z2),
            (-sx, z1),
            (-bx, z1),
        ]
    
        profile = (
            cq.Workplane("XZ")
            .polyline(pts)
            .close()
            .wire()
            .toPending()
            .extrude(depth)
        )
    
        return profile
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00671873/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00671873/gpt_generated.step')
