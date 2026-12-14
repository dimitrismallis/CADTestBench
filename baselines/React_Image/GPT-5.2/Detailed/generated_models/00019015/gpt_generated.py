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
        # Parameters
        cyl_h = 0.468766
        cyl_d = 1.31858
        cyl_r = cyl_d / 2.0
    
        prism_l = 1.5
        prism_w = 0.1875
        prism_h = 0.075
    
        # Cylinder centered on origin; extends from -cyl_h/2 to +cyl_h/2 in Z
        cyl = cq.Workplane("XY").cylinder(cyl_h, cyl_r, centered=True)
    
        # Prism centered on origin; move it so its bottom sits on cylinder top
        prism = (
            cq.Workplane("XY")
            .box(prism_l, prism_w, prism_h, centered=True)
            .translate((0, 0, cyl_h / 2.0 + prism_h / 2.0))
        )
    
        return cyl.union(prism)
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00019015/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00019015/gpt_generated.step')
