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
        # Dimensions (units as provided)
        base_len = 1.5
        base_wid = 0.153061
        base_hgt = 0.918367
    
        tier_len = 1.43878
        tier_wid = 0.841837  # interpreted as the rectangle's "width" in Y on the top face
        tier_hgt = 0.229592
    
        result = (
            cq.Workplane("XY")
            .box(base_len, base_wid, base_hgt, centered=True)
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(tier_len, tier_wid, centered=True)
            .extrude(tier_hgt, combine=True)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00997852/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00997852/gpt_generated.step')
