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
        base = 80.0          # wide base
        height = 8.0         # small height -> base angles ~ arctan((base/2)/height) close to 90°
        thickness = 20.0     # extrusion height in Z
    
        # Triangle vertices (isosceles, centered on X=0)
        p1 = (-base / 2.0, 0.0)
        p2 = ( base / 2.0, 0.0)
        p3 = (0.0, height)
    
        tri = (
            cq.Workplane("XY")
            .moveTo(*p1)
            .lineTo(*p2)
            .lineTo(*p3)
            .close()
        )
    
        result = tri.extrude(thickness)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00670466/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00670466/gpt_generated.step')
