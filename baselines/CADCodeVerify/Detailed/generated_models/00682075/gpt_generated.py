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
        # Step dimensions
        base_len = 0.75
        base_wid = 0.5
        step_height = 0.25
        step_depth = 0.25
    
        # Calculate lengths for each step
        len1 = base_len
        len2 = base_len - step_depth
        len3 = base_len - 2 * step_depth
    
        # Build the side profile as a closed wire (starting from bottom left, going CCW)
        # The profile is in the XY plane, with Z as the extrusion direction
        pts = [
            (0, 0),  # bottom left
            (len1, 0),  # bottom right
            (len1, base_wid),  # top right of base
            (len2, base_wid),  # right of 2nd step
            (len2, base_wid + step_height),  # top right of 2nd step
            (len3, base_wid + step_height),  # right of 3rd step
            (len3, base_wid + 2 * step_height),  # top right of 3rd step
            (0, base_wid + 2 * step_height),  # top left of 3rd step
            (0, 0),  # close the profile
        ]
    
        # Create the profile and extrude
        result = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(0.25)
            .translate((0.375, -0.25, -0.020659))
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00682075/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00682075/gpt_generated.step')
