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
        # --- Parameters (units as given) ---
        length = 0.75          # main body length (along Y in the sketch)
        main_w = 0.015         # main body width/thickness (along X in the sketch)
        extrude_h = 0.3        # 3D height (along Z)
    
        ext_w = 0.15           # top extension width (along X)
        ext_h = main_w         # top extension height (along Y), equal to main_w
    
        # Build a single L-shaped closed profile:
        # Start at (0,0) then go around the outer boundary CCW.
        l_profile = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .hLine(main_w)                         # to (main_w, 0)
            .vLine(length - ext_h)                 # to (main_w, length-ext_h)
            .hLine(ext_w - main_w)                 # to (ext_w, length-ext_h)
            .vLine(ext_h)                          # to (ext_w, length)
            .hLine(-ext_w)                         # to (0, length)
            .vLine(-length)                        # back to (0, 0)
            .close()
        )
    
        result = l_profile.extrude(extrude_h)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00672291/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00672291/gpt_generated.step')
