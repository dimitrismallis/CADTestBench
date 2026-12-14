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
        h = 20.0
        w = 3.0 * h
        thickness = 4.0  # small depth extrusion
    
        # Cutouts (rectangular pockets)
        cut_h = 0.5 * h
        right_len = 6.0
        left_len = 3.0 * right_len  # left is 3x longer
    
        # Cut full thickness through the part
        cut_depth = thickness
    
        # Centers so each cutout starts at an outer edge and goes inward by its length
        left_center_x = (-w / 2.0) + left_len / 2.0
        right_center_x = (w / 2.0) - right_len / 2.0
    
        # --- Build base solid ---
        part = cq.Workplane("XY").box(w, h, thickness, centered=(True, True, False))
    
        # --- Cut pockets from top face ---
        part = (
            part
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(left_center_x, 0).rect(left_len, cut_h).cutBlind(-cut_depth)
            .center(-left_center_x, 0)  # return to origin (undo previous center)
            .center(right_center_x, 0).rect(right_len, cut_h).cutBlind(-cut_depth)
        )
    
        return part
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00999126/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00999126/gpt_generated.step')
