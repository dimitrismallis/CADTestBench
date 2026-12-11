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
        # --- Parameters (mm) ---
        outer_d = 30.0
    
        total_len = 30.0
        half_len = total_len / 2.0
    
        # Two distinct inner diameters, with small ≈ 2/3 of large
        inner_d_large = 18.0
        inner_d_small = (2.0 / 3.0) * inner_d_large  # = 12.0
    
        # --- Build ---
        # First half: smaller hole
        first_half = (
            cq.Workplane("XY")
            .circle(outer_d / 2.0)
            .circle(inner_d_small / 2.0)
            .extrude(half_len)
        )
    
        # Second half: larger hole, sketched on the end face of the first half
        result = (
            first_half
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .circle(outer_d / 2.0)
            .circle(inner_d_large / 2.0)
            .extrude(half_len, combine=True)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00039681/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00039681/gpt_generated.step')
