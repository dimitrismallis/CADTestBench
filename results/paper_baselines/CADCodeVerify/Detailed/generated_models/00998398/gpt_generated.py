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
        # Parameters
        extrude_length = 0.75
        mid_length = 0.234841
        bottom_length = 0.11742
        mid_height = 0.280088
        top_height = 0.204477
        bottom_height = 0.279461
        mid_shift = 0.004644
        bottom_shift = 0.002349
    
        # Define pentagon vertices in order (counterclockwise)
        # 1. Top vertex
        v_top = (0, top_height)
        # 2. Middle left
        v_mid_left = (-mid_length/2 + mid_shift, 0)
        # 3. Bottom left
        v_bot_left = (-bottom_length/2 + bottom_shift, -bottom_height)
        # 4. Bottom right
        v_bot_right = (bottom_length/2 + bottom_shift, -bottom_height)
        # 5. Middle right
        v_mid_right = (mid_length/2 + mid_shift, 0)
    
        # List of points in order
        pts = [v_top, v_mid_left, v_bot_left, v_bot_right, v_mid_right]
    
        # Create the pentagon wire
        result = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(extrude_length)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00998398/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00998398/gpt_generated.step')
