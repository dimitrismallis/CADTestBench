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
        # Parameters for the steps
        base_width = 60
        base_height = 20
        step2_width = 40
        step2_height = 15
        step3_width = 20
        step3_height = 10
        depth = 40  # Extrusion depth
    
        # Calculate Y positions for each step
        y0 = 0
        y1 = y0 + base_height
        y2 = y1 + step2_height
        y3 = y2 + step3_height
    
        # X positions for each step (centered)
        x0_left = -base_width / 2
        x0_right = base_width / 2
        x1_left = -step2_width / 2
        x1_right = step2_width / 2
        x2_left = -step3_width / 2
        x2_right = step3_width / 2
    
        # Define the points for the closed profile (starting from bottom left, CCW)
        points = [
            (x0_left, y0),           # Bottom left of base
            (x0_right, y0),          # Bottom right of base
            (x0_right, y1),          # Top right of base
            (x1_right, y1),          # Bottom right of step 2
            (x1_right, y2),          # Top right of step 2
            (x2_right, y2),          # Bottom right of step 3
            (x2_right, y3),          # Top right of step 3
            (x2_left, y3),           # Top left of step 3
            (x2_left, y2),           # Bottom left of step 3
            (x1_left, y2),           # Top left of step 2
            (x1_left, y1),           # Bottom left of step 2
            (x0_left, y1),           # Top left of base
            (x0_left, y0),           # Close the profile
        ]
    
        result = (
            cq.Workplane("XY")
            .polyline(points)
            .close()
            .extrude(depth)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00682075/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00682075/gpt_generated.step')
