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
        # Given dimensions (units as provided)
        base_len = 0.307377
        base_wid = 0.307377
        base_h = 0.012295
    
        body_len = 0.307377
        body_wid = 0.184426
        body_h = 0.737705
    
        # Use XY as base plane; extrude along +Z (more reliable than changing planes)
        result = (
            cq.Workplane("XY")
            .rect(base_len, base_wid)
            .extrude(base_h)
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(body_len, body_wid)
            .extrude(body_h)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00522404/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00522404/gpt_generated.step')
