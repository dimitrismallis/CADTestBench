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
        # Parameters (units assumed to be mm or arbitrary units as requested)
        cyl_h = 1.5
        cyl_d = 0.6
        cyl_r = cyl_d / 2
    
        cut_len = 0.235   # along X
        cut_w   = cyl_d   # along Y
        cut_h   = 0.292   # depth into cylinder from the top
    
        # Base cylinder: place on XY with bottom at Z=0
        base = cq.Workplane("XY").cylinder(cyl_h, cyl_r, centered=(True, True, False))
    
        # Cut a rectangular pocket from the top center, extending downward
        result = (
            base
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(cut_len, cut_w, centered=True)
            .cutBlind(-cut_h)  # negative to cut down from the top face
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00001615/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00001615/gpt_generated.step')
