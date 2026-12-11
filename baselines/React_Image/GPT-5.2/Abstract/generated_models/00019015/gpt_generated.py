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
        # Parameters (mm)
        cyl_d = 60.0
        cyl_h = 12.0
    
        prism_len = 70.0          # slightly longer than cylinder diameter
        prism_w   = 12.0          # narrow
        prism_h   = 8.0           # short
    
        # Base cylinder (centered at origin, sitting on Z=0)
        cyl = cq.Workplane("XY").circle(cyl_d / 2).extrude(cyl_h)
    
        # Rectangular prism sitting on top of cylinder, oriented along X
        prism = (
            cq.Workplane("XY", origin=(0, 0, cyl_h + prism_h / 2))
            .box(prism_len, prism_w, prism_h)
        )
    
        return cyl.union(prism)
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00019015/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00019015/gpt_generated.step')
