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
        main_h = 0.375
        main_d = 1.5
        center_hole_d = 0.1875
        small_hole_d = 0.1125
        small_hole_r_offset = 0.24375  # radial offset from center
    
        # Main body
        result = (
            cq.Workplane("XY")
            .cylinder(main_h, main_d / 2.0, centered=(True, True, False))  # base at Z=0
            .faces(">Z").workplane()
            .hole(center_hole_d)  # through by default when depth=None
        )
    
        # Three holes in triangular (120°) pattern around center
        pts = [
            (small_hole_r_offset * math.cos(math.radians(a)),
             small_hole_r_offset * math.sin(math.radians(a)))
            for a in (0, 120, 240)
        ]
    
        result = (
            result
            .faces(">Z").workplane()
            .pushPoints(pts)
            .hole(small_hole_d)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00997300/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00997300/gpt_generated.step')
