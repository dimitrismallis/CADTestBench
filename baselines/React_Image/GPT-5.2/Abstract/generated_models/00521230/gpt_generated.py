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
        cyl_d = 12.0
        cyl_r = cyl_d / 2.0
        cyl_h = 120.0
    
        hole_d = 10.0  # slightly smaller than cylinder diameter
        hole_r = hole_d / 2.0
    
        # Cylinder centered at origin => top +cyl_h/2, bottom -cyl_h/2
        z_top = cyl_h * 0.35
        z_bot = -cyl_h * 0.35
    
        # Two bottom holes; one slightly closer to centerline (smaller |y|)
        y_bot_close = 1.5
        y_bot_far = 3.5
    
        # Top hole
        y_top = 2.5
    
        # --- Base solid ---
        body = cq.Workplane("XY").cylinder(cyl_h, cyl_r, centered=(True, True, True))
    
        # --- Cut holes ---
        # Make the holes as cylinders oriented along X, then subtract them.
        # Give them a length larger than the cylinder diameter so they surely cut through.
        cut_len = cyl_d * 3.0
    
        hole_pts = [
            (0.0, y_top, z_top),
            (0.0, y_bot_close, z_bot),
            (0.0, y_bot_far, z_bot),
        ]
    
        cutters = (
            cq.Workplane("YZ")
            .pushPoints([(y, z) for (_, y, z) in hole_pts])
            .circle(hole_r)
            .extrude(cut_len, both=True)  # extrude along +X and -X from the YZ plane
        )
    
        result = body.cut(cutters)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00521230/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00521230/gpt_generated.step')
