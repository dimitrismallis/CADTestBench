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
        # Parameters (units as provided)
        length = 0.74999
        width = 0.73843
        height = 0.11078
        fillet_r = 0.038
    
        # Keep fillet radius feasible
        max_r_plan = 0.5 * min(length, width) - 1e-6
        max_r_height = 0.5 * height - 1e-6
        r = min(fillet_r, max_r_plan, max_r_height)
    
        # Build solid first, then fillet edges
        result = (
            cq.Workplane("XY")
            .rect(length, width)
            .extrude(height)
            .edges()
            .fillet(r)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00521969/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00521969/gpt_generated.step')
