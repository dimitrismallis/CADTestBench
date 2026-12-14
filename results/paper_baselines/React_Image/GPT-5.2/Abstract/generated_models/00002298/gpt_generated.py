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
        base_len = 80.0   # X direction
        base_ht  = 40.0   # Y direction
        base_thk = 4.0    # slight extrude in Z
    
        cut_len = 30.0
        cut_ht  = 12.0
        cut_y_offset = 6.0  # slightly above midpoint of height (y=0)
    
        # --- Model ---
        base = cq.Workplane("XY").rect(base_len, base_ht).extrude(base_thk)
    
        # Rectangular cut-out located at midpoint of length (x=0) and above midpoint of height (y>0)
        result = (
            base
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, cut_y_offset)
            .rect(cut_len, cut_ht)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00002298/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00002298/gpt_generated.step')
