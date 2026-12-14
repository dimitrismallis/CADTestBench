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
        base_length = 1.48234
        base_width = 0.413495
        base_height = 0.039009
    
        # Right cutout
        right_cutout_length = 0.147465
        right_cutout_width = 0.183609
        right_cutout_offset = 0.115044  # from right edge
    
        # Left cutout
        left_cutout_length = 0.320737
        left_cutout_width = 0.187173
        left_cutout_offset = 0.101171  # from left edge
    
        # Calculate cutout positions (centered on XY)
        # The base is centered at (0,0), so edges are at +/- (length/2, width/2)
        # Right cutout center X: right edge - offset - (cutout_length/2)
        right_cutout_center_x = (base_length / 2) - right_cutout_offset - (right_cutout_length / 2)
        right_cutout_center_y = 0  # centered vertically
    
        # Left cutout center X: left edge + offset + (cutout_length/2)
        left_cutout_center_x = -(base_length / 2) + left_cutout_offset + (left_cutout_length / 2)
        left_cutout_center_y = 0  # centered vertically
    
        # Start with base rectangle
        result = (
            cq.Workplane("XY")
            .rect(base_length, base_width)
            # Right cutout
            .rect(right_cutout_length, right_cutout_width)
                .center(right_cutout_center_x, right_cutout_center_y)
            # Left cutout
            .rect(left_cutout_length, left_cutout_width)
                .center(left_cutout_center_x - right_cutout_center_x, 0)  # move relative from last center
            .extrude(base_height)
        )
    
        # Translate: X by 0.008832, Z by base_height/2 (to center vertically)
        result = result.translate((0.008832, 0, base_height / 2))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00999126/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00999126/gpt_generated.step')
