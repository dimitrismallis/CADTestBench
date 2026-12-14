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
        base_len = 1.5
        base_wid = 1.5
        height = 0.0255
    
        cut_len = 0.12
        cut_wid = 0.24
    
        # Base solid
        result = cq.Workplane("XY").box(base_len, base_wid, height, centered=True)
    
        # Center cutout (empty rectangle), cut through entire thickness
        result = (
            result
            .faces(">Z")
            .workplane()
            .rect(cut_len, cut_wid, centered=True)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00037161/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00037161/gpt_generated.step')
