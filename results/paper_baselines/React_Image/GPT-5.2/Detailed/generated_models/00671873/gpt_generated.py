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
        # Dimensions (units as given)
        base_len = 0.75
        width_y = 0.658737
        base_h = 0.284211
    
        step_len = 0.347368
        step_h = 0.135789
    
        total_h = base_h + step_h
    
        # Create side profile in XZ plane:
        # Base spans x: [0, base_len], z: [0, base_h]
        # Step spans x: [0, step_len], z: [base_h, total_h]
        profile = (
            cq.Workplane("XZ")
            .moveTo(0, 0)
            .lineTo(base_len, 0)
            .lineTo(base_len, base_h)
            .lineTo(step_len, base_h)
            .lineTo(step_len, total_h)
            .lineTo(0, total_h)
            .close()
        )
    
        # Extrude profile along Y to form the pedestal, centered about Y=0
        result = profile.extrude(width_y, both=True)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00671873/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00671873/gpt_generated.step')
