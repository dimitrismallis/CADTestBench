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
        # Dimensions (interpreting "units" as mm-equivalent CAD units)
        base_len = 1.125
        base_wid = 1.5
        base_h   = 0.06
    
        slot_len = 0.3825
        slot_wid = 0.7575
        slot_d   = 0.03  # must be < base_h
    
        # Base: sketch rectangle then extrude
        part = (
            cq.Workplane("XY")
            .rect(base_len, base_wid)
            .extrude(base_h)
        )
    
        # Slot: sketch on top face then negative extrude (cut)
        part = (
            part
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .rect(slot_len, slot_wid)
            .cutBlind(-slot_d)
        )
    
        return part
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00997580/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00997580/gpt_generated.step')
