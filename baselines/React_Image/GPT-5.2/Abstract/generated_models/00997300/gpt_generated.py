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
        cyl_d = 80.0          # main cylinder diameter
        cyl_h = 15.0          # main cylinder height (short)
    
        center_hole_d = cyl_d / 8.0  # as requested: 1/8th diameter of cylinder
    
        small_hole_d = center_hole_d * 0.5  # "even smaller" holes
        bolt_circle_r = center_hole_d * 1.2 # radius from center for the triangular pattern
    
        # --- Model ---
        result = (
            cq.Workplane("XY")
            .cylinder(cyl_h, cyl_d / 2.0)
            # Center through hole
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .hole(center_hole_d)
            # Three smaller holes around center, 120° apart
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .polarArray(bolt_circle_r, 0, 360, 3)
            .hole(small_hole_d)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00997300/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00997300/gpt_generated.step')
