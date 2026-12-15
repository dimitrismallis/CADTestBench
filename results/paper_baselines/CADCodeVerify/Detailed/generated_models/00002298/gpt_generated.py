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
        # Dimensions
        L = 0.75
        W = 0.28043
        H = 0.02045
    
        cut_L = 0.318403
        cut_W = 0.157741
        cut_H = H + 0.001  # Slightly deeper to ensure through cut
    
        # Calculate cut-out center position
        # Centered along X (length)
        cut_x = 0
        # Centered along Y (width), but offset above midpoint by 0.021963
        cut_y = 0.021963
        # Z: cut through entire height, so center at 0
    
        # Create main prism
        result = cq.Workplane("XY").box(L, W, H)
    
        # Cut-out
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .center(cut_x, cut_y)
            .rect(cut_L, cut_W)
            .cutBlind(-cut_H)
        )
    
        # Rotate -90 deg around X axis
        result = result.rotate((0,0,0), (1,0,0), -90)
    
        # After rotation, the box's center is still at (0,0,0), so no translation needed.
        # But to ensure it's centered and aligned, let's move it so that its center is at (0,0,0)
        # (box() is centered by default, so this is already the case)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00002298/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00002298/gpt_generated.step')
