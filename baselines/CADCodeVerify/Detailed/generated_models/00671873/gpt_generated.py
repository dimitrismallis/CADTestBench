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
        base_length = 0.75
        base_width = 0.658737
        base_height = 0.284211
    
        step_length = 0.347368
        step_width = base_width  # Not used in profile, extrusion only
        step_height = 0.135789
    
        # Build the 2D profile as a polyline (side view, XZ plane)
        # Start at (0,0)
        # Go right to (base_length, 0)
        # Up to (base_length, base_height)
        # Left to (step_length, base_height)
        # Up to (step_length, base_height + step_height)
        # Left to (0, base_height + step_height)
        # Down to (0,0)
        profile_pts = [
            (0, 0),
            (base_length, 0),
            (base_length, base_height),
            (step_length, base_height),
            (step_length, base_height + step_height),
            (0, base_height + step_height),
            (0, 0)
        ]
    
        result = (
            cq.Workplane("XZ")
            .polyline(profile_pts)
            .close()
            .extrude(base_width)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00671873/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00671873/gpt_generated.step')
