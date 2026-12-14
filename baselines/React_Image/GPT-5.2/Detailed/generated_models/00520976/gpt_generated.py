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
        # Parameters (units as given in prompt)
        base_w = 0.75
        base_d = 0.75
        base_h = 0.25
    
        cut_w = base_w / 5.0  # 0.15
        cut_d = base_d / 5.0  # 0.15
        cut_depth = 0.5       # negative extrude amount
    
        # Base solid (centered on origin)
        result = cq.Workplane("XY").box(base_w, base_d, base_h, centered=(True, True, False))
    
        # Place the cut square so its top-right corner matches the base's top-right corner.
        # Base top-right corner in XY is at (base_w/2, base_d/2).
        # For a centered rectangle, its top-right corner is at (center_x + cut_w/2, center_y + cut_d/2).
        center_x = base_w / 2.0 - cut_w / 2.0
        center_y = base_d / 2.0 - cut_d / 2.0
    
        # Cut from the top face downward by cut_depth
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(center_x, center_y)
            .rect(cut_w, cut_d)
            .cutBlind(-cut_depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00520976/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00520976/gpt_generated.step')
