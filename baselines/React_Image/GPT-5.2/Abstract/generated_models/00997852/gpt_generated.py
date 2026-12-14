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
        base_len = 60.0
        base_wid = 40.0
        base_h   = 12.0
    
        top_len  = 45.0
        top_wid  = 28.0
        top_h    = 10.0
    
        # Base block, then a smaller centered block extruded from the top face
        result = (
            cq.Workplane("XY")
            .rect(base_len, base_wid)
            .extrude(base_h)
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .rect(top_len, top_wid)
            .extrude(top_h)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00997852/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00997852/gpt_generated.step')
