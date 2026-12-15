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
        base_length = 0.676776
        base_width = 0.20312
        extrude_depth = 0.75
        x_translate = -0.349931
    
        # Key y-values (heights)
        y_base = 0.0
        y_peak1 = 0.102138
        y_trough1 = 0.059507
        y_peak2 = 0.135891
        y_trough2 = 0.05773
        y_peak3 = 0.089704
    
        # Assign x-positions for each feature along the base
        # We'll distribute the features proportionally along the base
        # Let's define the following x-positions:
        # 0: left base
        # x1: peak1
        # x2: trough1
        # x3: peak2 (center)
        # x4: trough2
        # x5: peak3
        # base_length: right base
    
        # For a visually balanced profile, let's assign:
        x0 = 0.0
        x1 = 0.13 * base_length
        x2 = 0.23 * base_length
        x3 = 0.5 * base_length
        x4 = 0.77 * base_length
        x5 = 0.87 * base_length
        x6 = base_length
    
        # Define the profile points (from left to right, then close the base)
        profile_pts = [
            (x0, y_base),           # left base
            (x1, y_peak1),          # first peak
            (x2, y_trough1),        # first trough
            (x3, y_peak2),          # center peak (equilateral)
            (x4, y_trough2),        # second trough
            (x5, y_peak3),          # third peak
            (x6, y_base),           # right base
            (x6, -base_width),      # right base bottom
            (x0, -base_width),      # left base bottom
            (x0, y_base),           # close
        ]
    
        # Create the 2D profile
        wp = cq.Workplane("XY")
        wp = wp.polyline(profile_pts).close()
        # Extrude
        solid = wp.extrude(extrude_depth)
        # Translate along x-axis
        solid = solid.translate((x_translate, 0, 0))
        return solid
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00671898/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00671898/gpt_generated.step')
