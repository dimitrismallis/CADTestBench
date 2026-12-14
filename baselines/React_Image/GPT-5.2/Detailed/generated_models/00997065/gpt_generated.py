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
        base_len_x = 1.1056
        base_wid_y = 1.22951
    
        tab_len_x = 1.76342
        tab_wid_y = 0.368852
    
        extrude_depth = 0.122951
    
        # Tab centers so their inner edges coincide with base left/right edges
        x_right_center = (base_len_x / 2.0) + (tab_len_x / 2.0)
        x_left_center  = -(base_len_x / 2.0) - (tab_len_x / 2.0)
    
        # Build all rectangles as 2D wires, then combine into a single face, then extrude once
        profile = (
            cq.Workplane("XY")
            # base rectangle at origin
            .rect(base_len_x, base_wid_y)
            # add two tab rectangles
            .pushPoints([(x_left_center, 0.0), (x_right_center, 0.0)])
            .rect(tab_len_x, tab_wid_y)
            # combine overlapping wires into one closed profile (face)
            .combine()
        )
    
        result = profile.extrude(extrude_depth)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00997065/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00997065/gpt_generated.step')
