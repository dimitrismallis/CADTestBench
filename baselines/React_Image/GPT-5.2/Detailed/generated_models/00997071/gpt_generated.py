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
        # --- Parameters (units as given) ---
        main_len = 0.636792
        main_wid = 0.56638
    
        tab_len = 0.636792 + 0.113207 * 2
        tab_wid = 0.141509
    
        height = 0.099057
    
        hole_d = 0.318396
    
        # Tabs centered on the left/right edges of the main rectangle
        x_off = main_len / 2.0 + tab_len / 2.0
    
        # --- Build 2D profile (pending wires), then combine into a single face ---
        wp = (
            cq.Workplane("XY")
            .rect(main_len, main_wid)
            .pushPoints([(-x_off, 0.0), (x_off, 0.0)])
            .rect(tab_len, tab_wid)
            .combine()  # combine wires into a face (2D boolean)
        )
    
        # --- Extrude and cut center hole ---
        result = (
            wp.extrude(height)
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .hole(hole_d)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00997071/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00997071/gpt_generated.step')
