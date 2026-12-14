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
        w = 20.0              # prism width (Y)
        l = 2.0 * w           # prism length (X)
        h = 12.0              # prism height (Z)
    
        # "1/4th the size" -> set cylinder diameter ~ 1/4 prism width, height ~ 1/4 prism height
        cyl_d = w / 4.0
        cyl_r = cyl_d / 2.0
        cyl_h = h / 4.0
    
        # Two cylinders, symmetric, parallel (same axis), attached to bottom face
        x_offset = l / 4.0
        pts = [(-x_offset, 0.0), (x_offset, 0.0)]
    
        base = cq.Workplane("XY").box(l, w, h, centered=True)
    
        result = (
            base.faces("<Z")
            .workplane(centerOption="CenterOfMass")
            .pushPoints(pts)
            .circle(cyl_r)
            .extrude(-cyl_h, combine=True)   # extrude downward from the bottom face
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00520321/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00520321/gpt_generated.step')
