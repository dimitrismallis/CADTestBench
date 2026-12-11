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
        leg_len = 30.0        # outside length of each leg
        arm_thk = 5.0         # thickness of the arms in the L profile
        extrude_h = 8.0       # extrusion height (+Z)
    
        # L profile as a single closed loop (counter-clockwise)
        # Outer corner at (0,0), extends in +X and +Y.
        pts = [
            (0, 0),
            (leg_len, 0),
            (leg_len, arm_thk),
            (arm_thk, arm_thk),
            (arm_thk, leg_len),
            (0, leg_len),
        ]
    
        l_profile = (
            cq.Workplane("XY")
            .moveTo(*pts[0])
            .polyline(pts[1:])
            .close()
        )
    
        bracket = l_profile.extrude(extrude_h)
        return bracket
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00996329/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00996329/gpt_generated.step')
