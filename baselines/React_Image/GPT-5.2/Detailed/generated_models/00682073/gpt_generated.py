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
        # Dimensions (in "units", treated as mm by CadQuery)
        base_len = 0.75   # X
        base_wid = 0.5    # Y
        base_h   = 0.75   # Z
    
        cut_len  = 0.25   # X
        cut_wid  = 0.5    # Y
        cut_depth = 0.25  # Z (downward from top)
    
        # Build base block
        result = (
            cq.Workplane("XY")
            .rect(base_len, base_wid)
            .extrude(base_h)
            # Cutout from the top face:
            .faces(">Z").workplane(centerOption="CenterOfMass")
            # Center in X, align top edge in Y (top edge at +base_wid/2)
            .center(0, base_wid/2 - cut_wid/2)
            .rect(cut_len, cut_wid)
            .cutBlind(-cut_depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00682073/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00682073/gpt_generated.step')
