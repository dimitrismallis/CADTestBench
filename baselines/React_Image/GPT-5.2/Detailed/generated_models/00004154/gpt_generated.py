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
        length = 0.70588
        width  = 0.40809
        height = 0.22059
        fillet_r = 0.08
    
        # Box is centered at origin by default; then move it up so base center is at (0,0,0)
        result = (
            cq.Workplane("XY")
            .box(length, width, height, centered=True)
            .edges("|Z")
            .fillet(fillet_r)
            .translate((0, 0, height / 2.0))
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00004154/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00004154/gpt_generated.step')
