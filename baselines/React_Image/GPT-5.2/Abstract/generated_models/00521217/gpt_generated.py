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
        big_d = 60.0
        big_r = big_d / 2.0
        big_h = 20.0
    
        small_r = big_r / 2.0          # half the diameter -> half the radius
        small_h = big_h * 5.0          # five times the length/height of the first cylinder
    
        # --- Model ---
        big = cq.Workplane("XY").circle(big_r).extrude(big_h)
    
        # Create smaller, longer cylinder from the bottom face, extruding downward
        result = (
            big
            .faces("<Z").workplane(centerOption="CenterOfMass")
            .circle(small_r)
            .extrude(-small_h, combine=True)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00521217/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00521217/gpt_generated.step')
