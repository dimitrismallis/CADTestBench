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
        length = 80.0
        width_base = 40.0
        width_top = 32.0   # slightly smaller width, same length
        height = 12.0      # both tiers extruded by same amount
    
        # Base tier
        result = (
            cq.Workplane("XY")
            .rect(length, width_base)
            .extrude(height)
        )
    
        # Top tier (centered on same position, extruded same height)
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .rect(length, width_top)
            .extrude(height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00984833/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00984833/gpt_generated.step')
