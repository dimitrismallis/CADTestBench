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
        cyl_diameter = 120.0   # very large diameter
        cyl_height   = 12.0    # short cylinder
        cutout_d     = 10.0    # small central circular cutout
    
        result = (
            cq.Workplane("XY")
            .circle(cyl_diameter / 2.0)
            .extrude(cyl_height)
            .faces(">Z")
            .workplane()
            .hole(cutout_d)  # through-hole cut at center
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00009044/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00009044/gpt_generated.step')
