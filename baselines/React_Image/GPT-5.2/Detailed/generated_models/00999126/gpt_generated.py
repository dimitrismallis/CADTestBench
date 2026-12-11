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
        # --- Parameters (units as provided) ---
        L = 1.48234
        W = 0.413495
        H = 0.039009
    
        # Right cutout
        r_len = 0.147465   # along X
        r_wid = 0.183609   # along Y
        r_off = 0.115044   # from right edge to nearest cutout edge
    
        # Left cutout
        l_len = 0.320737   # along X
        l_wid = 0.187173   # along Y
        l_off = 0.101171   # from left edge to nearest cutout edge
    
        # Plate is centered at origin in XY
        x_right_edge = L / 2.0
        x_left_edge = -L / 2.0
    
        # Interpret offsets as: from outer edge to the nearest edge of the cutout
        x_right_center = x_right_edge - r_off - r_len / 2.0
        x_left_center = x_left_edge + l_off + l_len / 2.0
        y_center = 0.0  # centered in Y
    
        # Base solid (centered in Z by default, will translate later)
        base = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # Cut the two rectangular notches through full thickness
        result = (
            base
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(x_right_center, y_center).rect(r_len, r_wid).cutBlind(-H)
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(x_left_center, y_center).rect(l_len, l_wid).cutBlind(-H)
        )
    
        # Adjust: shift in X and move up by half height
        result = result.translate((0.008832, 0.0, H / 2.0))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00999126/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00999126/gpt_generated.step')
