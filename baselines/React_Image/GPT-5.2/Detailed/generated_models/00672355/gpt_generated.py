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
        # Parameters (units as given)
        cyl_d = 0.95
        cyl_r = cyl_d / 2.0
        cyl_h = 0.475
    
        rect_w = 0.76   # approx 4/5 of circle diameter
        rect_l = 0.70
        rect_extrude_h = 0.2375  # about half cylinder height
    
        # Base cylinder
        result = (
            cq.Workplane("XY")
            .circle(cyl_r)
            .extrude(cyl_h)
            # Top rectangular boss
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .rect(rect_w, rect_l)
            .extrude(rect_extrude_h)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00672355/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00672355/gpt_generated.step')
